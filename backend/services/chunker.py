"""Text chunking utilities that preserve PDF page metadata."""
from __future__ import annotations


def chunk_pages(pages: list[dict], chunk_size: int = 1200, overlap: int = 200) -> list[dict]:
    """Split page text into overlapping chunks with page_number metadata."""
    chunks: list[dict] = []
    step = max(chunk_size - overlap, 1)
    for page in pages:
        text = " ".join(page["text"].split())
        page_number = int(page["page_number"])
        for start in range(0, len(text), step):
            chunk_text = text[start : start + chunk_size].strip()
            if not chunk_text:
                continue
            chunks.append(
                {
                    "text": chunk_text,
                    "metadata": {
                        "page_number": page_number,
                        "chunk_index": len(chunks),
                    },
                }
            )
            if start + chunk_size >= len(text):
                break
    return chunks

