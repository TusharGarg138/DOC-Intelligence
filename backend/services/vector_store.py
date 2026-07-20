"""ChromaDB storage and retrieval helpers."""
from __future__ import annotations

import logging
import os
from typing import Any

import chromadb
import google.generativeai as genai

from services.rate_limiter import gemini_rate_limiter

logger = logging.getLogger(__name__)

CHROMA_PATH = "./chroma_db"
EMBEDDING_MODEL = "models/gemini-embedding-001"


def _client() -> chromadb.PersistentClient:
    return chromadb.PersistentClient(path=CHROMA_PATH)


def _configure() -> None:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    genai.configure(api_key=api_key)


def embed_texts(texts: list[str], task_type: str) -> list[list[float]]:
    """Create Gemini embeddings with rate limiting before every API call."""
    _configure()
    embeddings: list[list[float]] = []
    for text in texts:
        gemini_rate_limiter.wait()
        result = genai.embed_content(
            model=EMBEDDING_MODEL,
            content=text,
            task_type=task_type,
        )
        embeddings.append(result["embedding"])
    return embeddings


def collection_exists(doc_id: str) -> bool:
    """Return whether a Chroma collection exists for a document."""
    try:
        _client().get_collection(doc_id)
        return True
    except Exception:
        return False


def create_and_populate(doc_id: str, chunks: list[dict]) -> None:
    """Create a Chroma collection and populate it with chunks."""
    client = _client()
    try:
        try:
            client.delete_collection(doc_id)
        except Exception:
            pass
        collection = client.create_collection(doc_id)
        documents = [chunk["text"] for chunk in chunks]
        ids = [f"{doc_id}-{i}" for i in range(len(chunks))]
        metadatas = [chunk["metadata"] for chunk in chunks]
        embeddings = embed_texts(documents, task_type="retrieval_document")
        collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
    except Exception:
        logger.exception("Failed to populate vector store for %s", doc_id)
        raise


def search(doc_id: str, query: str, top_k: int = 5) -> list[dict[str, Any]]:
    """Search the document collection and return ranked chunks."""
    collection = _client().get_collection(doc_id)
    query_embedding = embed_texts([query], task_type="retrieval_query")[0]
    results = collection.query(query_embeddings=[query_embedding], n_results=top_k)
    rows: list[dict[str, Any]] = []
    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    for document, metadata, distance in zip(documents, metadatas, distances):
        score = max(0.0, min(1.0, 1.0 - float(distance)))
        rows.append({"text": document, "metadata": metadata, "score": score})
    return rows


def get_all_chunks(doc_id: str) -> list[dict[str, Any]]:
    """Return all chunks for a document."""
    collection = _client().get_collection(doc_id)
    results = collection.get(include=["documents", "metadatas"])
    rows = []
    for document, metadata in zip(results.get("documents", []), results.get("metadatas", [])):
        rows.append({"text": document, "metadata": metadata})
    rows.sort(key=lambda row: (row["metadata"].get("page_number", 0), row["metadata"].get("chunk_index", 0)))
    return rows


