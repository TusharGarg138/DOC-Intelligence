"""Upload and document listing routes."""
from __future__ import annotations

import json
import logging
import os
import shutil
import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, File, HTTPException, UploadFile

from models.schemas import DocumentMeta, UploadResponse
from services import chunker, pdf_parser, vector_store

logger = logging.getLogger(__name__)
router = APIRouter()

MAX_FILE_SIZE = 50 * 1024 * 1024


@router.post("/upload", response_model=UploadResponse, summary="Upload and index a PDF")
async def upload_pdf(file: UploadFile = File(...)) -> UploadResponse:
    """Accept any PDF, parse it, chunk it, and index it in ChromaDB."""
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    content_type = (file.content_type or "").lower()
    if content_type and content_type not in {"application/pdf", "application/octet-stream"}:
        raise HTTPException(status_code=400, detail="Uploaded file must be a PDF")

    doc_id = str(uuid.uuid4())
    pdf_path = os.path.join("uploads", f"{doc_id}.pdf")
    try:
        size = 0
        with open(pdf_path, "wb") as destination:
            while True:
                block = await file.read(1024 * 1024)
                if not block:
                    break
                size += len(block)
                if size > MAX_FILE_SIZE:
                    raise HTTPException(status_code=400, detail="PDF must be 50MB or smaller")
                destination.write(block)

        pages = pdf_parser.parse_pdf(pdf_path)
        chunks = chunker.chunk_pages(pages)
        vector_store.create_and_populate(doc_id, chunks)

        meta = DocumentMeta(
            doc_id=doc_id,
            filename=file.filename,
            page_count=len(pages),
            chunk_count=len(chunks),
            upload_time=datetime.now(timezone.utc).isoformat(),
        )
        with open(os.path.join("metadata", f"{doc_id}.json"), "w", encoding="utf-8") as handle:
            json.dump(meta.model_dump(), handle, indent=2)
        return UploadResponse(**meta.model_dump(), status="indexed")
    except HTTPException:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        raise
    except Exception:
        logger.exception("Upload failed for %s", file.filename)
        if os.path.exists(pdf_path):
            os.remove(pdf_path)
        raise HTTPException(status_code=500, detail="Failed to process PDF") from None
    finally:
        await file.close()


@router.get("/documents", response_model=list[DocumentMeta], summary="List uploaded documents")
def list_documents() -> list[DocumentMeta]:
    """List all uploaded documents from the metadata folder."""
    try:
        documents: list[DocumentMeta] = []
        os.makedirs("metadata", exist_ok=True)
        for name in os.listdir("metadata"):
            if not name.endswith(".json"):
                continue
            with open(os.path.join("metadata", name), encoding="utf-8") as handle:
                documents.append(DocumentMeta(**json.load(handle)))
        documents.sort(key=lambda doc: doc.upload_time, reverse=True)
        return documents
    except Exception:
        logger.exception("Failed to list documents")
        raise HTTPException(status_code=500, detail="Failed to list documents") from None


def remove_document_files(doc_id: str) -> None:
    """Best-effort cleanup helper for local document artifacts."""
    for folder, suffix in [("uploads", ".pdf"), ("metadata", ".json")]:
        path = os.path.join(folder, f"{doc_id}{suffix}")
        if os.path.exists(path):
            os.remove(path)
    cache_dir = "cache"
    if os.path.isdir(cache_dir):
        for name in os.listdir(cache_dir):
            if name.startswith(doc_id):
                os.remove(os.path.join(cache_dir, name))
    shutil.rmtree(os.path.join("chroma_db", doc_id), ignore_errors=True)

