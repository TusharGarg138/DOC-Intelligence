"""Summary routes with local caching."""
from __future__ import annotations

import json
import logging
import os

from fastapi import APIRouter, HTTPException

from models.schemas import SummaryResponse
from services import llm_service, vector_store

logger = logging.getLogger(__name__)
router = APIRouter()


def _cache_path(doc_id: str) -> str:
    return os.path.join("cache", f"{doc_id}_summary.json")


@router.get("/summary/{doc_id}", response_model=SummaryResponse, summary="Generate a document summary")
def get_summary(doc_id: str) -> SummaryResponse:
    """Return a cached or generated summary."""
    if not os.path.exists(os.path.join("metadata", f"{doc_id}.json")):
        raise HTTPException(status_code=404, detail="Document not found")
    path = _cache_path(doc_id)
    try:
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                return SummaryResponse(**json.load(handle))

        chunks = vector_store.get_all_chunks(doc_id)
        text = "\n\n".join(chunk["text"] for chunk in chunks)[:6000]
        payload = llm_service.generate_summary(text)
        response = SummaryResponse(doc_id=doc_id, **payload)
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(response.model_dump(), handle, indent=2)
        return response
    except Exception:
        logger.exception("Summary generation failed for %s", doc_id)
        raise HTTPException(status_code=500, detail="Failed to generate summary") from None


@router.delete("/summary/{doc_id}/cache", response_model=dict, summary="Delete cached summary")
def delete_summary_cache(doc_id: str) -> dict:
    """Delete the cached summary for a document."""
    if not os.path.exists(os.path.join("metadata", f"{doc_id}.json")):
        raise HTTPException(status_code=404, detail="Document not found")
    try:
        path = _cache_path(doc_id)
        if os.path.exists(path):
            os.remove(path)
        return {"status": "deleted"}
    except Exception:
        logger.exception("Failed to delete summary cache for %s", doc_id)
        raise HTTPException(status_code=500, detail="Failed to delete cache") from None

