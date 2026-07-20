"""RAGAS evaluation for Document Intelligence Platform.

Works with any document type.

Usage:
  python evaluation/run_ragas.py --doc_id <doc_id>
  python evaluation/run_ragas.py --doc_id <doc_id> --api_url http://localhost:8000
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
from pathlib import Path

import requests
from datasets import Dataset
from langchain_google_genai import GoogleGenerativeAI
from ragas import evaluate
from ragas.llms import LangchainLLMWrapper
from ragas.metrics import answer_relevancy, context_precision, faithfulness


TEST_QUESTIONS = [
    "What is this document about?",
    "What are the main topics covered?",
    "Who are the key people or organizations mentioned?",
    "What are the most important findings or conclusions?",
    "What problem does this document address?",
    "What recommendations or suggestions are made?",
    "What data or evidence is presented?",
    "What are the limitations or risks mentioned?",
    "What definitions or key terms are explained?",
    "What is the document's main argument or thesis?",
    "What actions or next steps are suggested?",
    "What time period or dates are referenced?",
    "What methodology or approach is described?",
    "What outcomes or results are reported?",
    "What is the target audience for this document?",
]


def ask(api_url: str, doc_id: str, question: str) -> dict:
    """Call the platform ask endpoint."""
    response = requests.post(
        f"{api_url.rstrip('/')}/api/ask",
        json={"doc_id": doc_id, "question": question},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()


def build_dataset(api_url: str, doc_id: str) -> Dataset:
    """Build a RAGAS dataset from API answers and citation snippets."""
    rows = []
    for question in TEST_QUESTIONS:
        payload = ask(api_url, doc_id, question)
        rows.append(
            {
                "question": question,
                "answer": payload.get("answer", ""),
                "contexts": [item.get("snippet", "") for item in payload.get("citations", [])],
                "ground_truth": "",
            }
        )
    return Dataset.from_list(rows)


def save_results(doc_id: str, scores: dict, rows: list[dict]) -> None:
    """Save per-document and latest evaluation results."""
    output_dir = Path("evaluation")
    output_dir.mkdir(exist_ok=True)
    payload = {"doc_id": doc_id, "scores": scores, "rows": rows}
    latest_path = output_dir / "results_latest.json"
    doc_path = output_dir / f"results_{doc_id}.json"
    latest_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    doc_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    frontend_public = Path("frontend/public/evaluation")
    if frontend_public.exists():
        shutil.copyfile(latest_path, frontend_public / "results_latest.json")


def print_table(scores: dict) -> None:
    """Print a compact pass/fail table."""
    print("\nRAGAS Results")
    print("| Metric | Score | Status |")
    print("|---|---:|---|")
    for key in ["faithfulness", "answer_relevancy", "context_precision"]:
        score = float(scores.get(key, 0.0))
        status = "PASS" if score > 0.7 else "FAIL"
        print(f"| {key.replace('_', ' ').title()} | {score:.3f} | {status} |")


def main() -> None:
    """Run RAGAS evaluation."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--doc_id", required=True)
    parser.add_argument("--api_url", default="http://localhost:8000")
    args = parser.parse_args()

    if not os.getenv("GEMINI_API_KEY") and not os.getenv("GOOGLE_API_KEY"):
        raise SystemExit("Set GEMINI_API_KEY or GOOGLE_API_KEY before running evaluation.")

    dataset = build_dataset(args.api_url, args.doc_id)
    judge = LangchainLLMWrapper(GoogleGenerativeAI(model="gemini-2.5-flash", temperature=0))
    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy, context_precision],
        llm=judge,
    )
    scores = result.to_pandas().mean(numeric_only=True).to_dict()
    print_table(scores)
    save_results(args.doc_id, scores, dataset.to_list())


if __name__ == "__main__":
    main()

