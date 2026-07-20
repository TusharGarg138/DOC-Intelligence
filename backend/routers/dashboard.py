"""Structured data extraction dashboard routes."""
from __future__ import annotations

import json
import logging
import os

from fastapi import APIRouter, HTTPException

from models.schemas import DashboardResponse
from services import llm_service, vector_store

logger = logging.getLogger(__name__)
router = APIRouter()


def _cache_path(doc_id: str) -> str:
    return os.path.join("cache", f"{doc_id}_dashboard.json")


def _clean_metric(metric: dict) -> dict | None:
    """Normalize an extracted metric for the response schema."""
    name = str(metric.get("name", "")).strip()
    context = str(metric.get("context", "")).strip()
    if not name:
        return None
    try:
        value = float(metric.get("value", 0))
    except (TypeError, ValueError):
        return None
    return {
        "name": name,
        "value": value,
        "unit": str(metric.get("unit", "")).strip(),
        "context": context,
    }


def _clean_key_fact(fact: dict) -> dict | None:
    """Normalize an extracted key fact for the response schema."""
    label = str(fact.get("label", "")).strip()
    value = str(fact.get("value", "")).strip()
    if not label or not value:
        return None
    return {"label": label, "value": value}


def _clean_table(table: dict) -> dict | None:
    """Normalize an extracted table for the response schema."""
    title = str(table.get("title", "Table")).strip() or "Table"
    headers = [str(item) for item in table.get("headers", []) if str(item).strip()]
    rows = [[str(cell) for cell in row] for row in table.get("rows", []) if isinstance(row, list)]
    if not headers or not rows:
        return None
    return {"title": title, "headers": headers, "rows": rows}


@router.get("/dashboard/{doc_id}", response_model=DashboardResponse, summary="Extract structured document data")
def get_dashboard(doc_id: str) -> DashboardResponse:
    """Return cached or generated structured document data."""
    if not os.path.exists(os.path.join("metadata", f"{doc_id}.json")):
        raise HTTPException(status_code=404, detail="Document not found")
    path = _cache_path(doc_id)
    try:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                return DashboardResponse(**json.load(handle))

        chunks = vector_store.get_all_chunks(doc_id)
        text = "\n\n".join(chunk["text"] for chunk in chunks)[:12000]
        extracted = llm_service.extract_structured_data(text)

        seen_metrics = set()
        metrics = []
        for raw_metric in extracted.get("metrics", []):
            metric = _clean_metric(raw_metric)
            if metric is None:
                continue
            key = (metric["name"].lower(), metric["context"].lower())
            if key in seen_metrics:
                continue
            seen_metrics.add(key)
            metrics.append(metric)

        key_facts = [fact for fact in (_clean_key_fact(item) for item in extracted.get("key_facts", [])) if fact]
        tables = [table for table in (_clean_table(item) for item in extracted.get("tables", [])) if table]

        response = DashboardResponse(
            doc_id=doc_id,
            metrics=metrics,
            key_facts=key_facts,
            tables=tables,
        )
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(response.model_dump(), handle, indent=2)
        return response
    except HTTPException:
        raise
    except Exception:
        logger.exception("Dashboard extraction failed for %s", doc_id)
        raise HTTPException(status_code=500, detail="Failed to extract dashboard data. Try again after a minute if Gemini quota was reached.") from None
