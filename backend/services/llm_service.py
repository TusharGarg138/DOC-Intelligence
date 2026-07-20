"""Gemini-powered answer, summary, and extraction helpers."""
from __future__ import annotations

import json
import logging
import os
import re
import time
from typing import Any

import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted

from services.rate_limiter import gemini_rate_limiter

logger = logging.getLogger(__name__)


def _configure() -> None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    genai.configure(api_key=api_key)


def _retry_delay_seconds(error: ResourceExhausted) -> float:
    """Extract Gemini retry delay from a quota error, with a safe fallback."""
    for detail in getattr(error, "details", []) or []:
        retry_delay = getattr(detail, "retry_delay", None)
        if retry_delay is not None:
            seconds = getattr(retry_delay, "seconds", 0) or 0
            nanos = getattr(retry_delay, "nanos", 0) or 0
            return max(float(seconds) + float(nanos) / 1_000_000_000, 30.0)
    match = re.search(r"retry in ([0-9.]+)s", str(error), re.IGNORECASE)
    if match:
        return max(float(match.group(1)), 30.0)
    return 35.0


def _generate(prompt: str, temperature: float) -> str:
    _configure()
    model = genai.GenerativeModel(
        "gemini-2.5-flash",
        generation_config={"temperature": temperature},
    )
    last_error: Exception | None = None
    for attempt in range(3):
        gemini_rate_limiter.wait()
        try:
            response = model.generate_content(prompt)
            return getattr(response, "text", "") or ""
        except ResourceExhausted as error:
            last_error = error
            delay = _retry_delay_seconds(error)
            logger.error("Gemini quota limit reached; retrying in %.1f seconds", delay)
            time.sleep(delay)
    if last_error is not None:
        raise last_error
    return ""


def _json_from_text(text: str, empty: dict[str, Any]) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        if cleaned.lower().startswith("json"):
            cleaned = cleaned[4:].strip()
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else empty
    except Exception:
        logger.error("Failed to parse JSON returned by Gemini", exc_info=True)
        return empty


def answer_question(question: str, context: str) -> str:
    """Answer a question using retrieved context only."""
    prompt = f"""
You answer questions about uploaded PDF documents.
Use only the context below. If the answer is not in the context, say so briefly.
Keep the response clear and grounded in the cited material.

Context:
{context}

Question: {question}
Answer:
"""
    return _generate(prompt, temperature=0.1).strip()


def generate_summary(text: str) -> dict[str, Any]:
    """Generate a generic document summary as structured JSON."""
    prompt = f"""
Summarize this document for a general reader. Return strict JSON with keys:
overview: string
highlights: array of strings
key_details: array of strings
takeaways: array of strings

Document:
{text}
"""
    empty = {"overview": "", "highlights": [], "key_details": [], "takeaways": []}
    return _json_from_text(_generate(prompt, temperature=0.3), empty)


def extract_structured_data(text: str) -> dict[str, Any]:
    """Extract generic structured facts, metrics, and tables as JSON."""
    prompt = f"""
Extract useful structured data from this document text. Avoid domain-specific assumptions.
Return strict JSON with:
metrics: array of objects with name, value, unit, context. value must be numeric.
key_facts: array of objects with label, value.
tables: array of objects with title, headers, rows.
If nothing is present, return empty arrays.

Text:
{text}
"""
    empty = {"metrics": [], "key_facts": [], "tables": []}
    return _json_from_text(_generate(prompt, temperature=0.0), empty)
