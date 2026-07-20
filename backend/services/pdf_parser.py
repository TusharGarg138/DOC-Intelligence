"""PDF text extraction utilities."""
import logging

import fitz

logger = logging.getLogger(__name__)


def parse_pdf(path: str) -> list[dict]:
    """Return page-numbered text blocks from a PDF."""
    pages: list[dict] = []
    try:
        with fitz.open(path) as document:
            for index, page in enumerate(document, start=1):
                text = page.get_text("text").strip()
                if text:
                    pages.append({"page_number": index, "text": text})
    except Exception:
        logger.exception("Failed to parse PDF at %s", path)
        raise
    return pages

