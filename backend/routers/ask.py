"""Question answering route."""
from __future__ import annotations

import logging
import os

from fastapi import APIRouter, HTTPException

from models.schemas import AskRequest, AskResponse, Citation
from services import llm_service, vector_store

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/ask", response_model=AskResponse, summary="Ask a question about a document")
def ask_document(request: AskRequest) -> AskResponse:
    """Answer a question using top matching document chunks."""
    if not os.path.exists(os.path.join("metadata", f"{request.doc_id}.json")):
        raise HTTPException(status_code=404, detail="Document not found")
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question is required")
    try:
        matches = vector_store.search(request.doc_id, request.question, top_k=5)
        context = "\n\n".join(
            f"[Page {item['metadata'].get('page_number', '?')}]: {item['text']}" for item in matches
        )
        answer = llm_service.answer_question(request.question, context)
        citations = [
            Citation(
                page_number=int(item["metadata"].get("page_number", 0)),
                snippet=item["text"][:500],
                relevance_score=float(item["score"]),
            )
            for item in matches
        ]
        return AskResponse(answer=answer, citations=citations, doc_id=request.doc_id)
    except Exception:
        logger.exception("Question answering failed for %s", request.doc_id)
        raise HTTPException(status_code=500, detail="Failed to answer question") from None

