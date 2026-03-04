"""PDF → list of PIL images conversion service."""
from __future__ import annotations

import io
from typing import TYPE_CHECKING

from app.core.logging import get_logger

log = get_logger(__name__)

try:
    import fitz  # PyMuPDF
    _HAS_PYMUPDF = True
except ImportError:
    _HAS_PYMUPDF = False


def pdf_to_images(pdf_bytes: bytes, dpi: int = 200) -> list[bytes]:
    """Convert each PDF page to PNG bytes. Requires PyMuPDF."""
    if not _HAS_PYMUPDF:
        raise RuntimeError("PyMuPDF (fitz) is required for PDF support. Install it: pip install pymupdf")

    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    images: list[bytes] = []

    for page_idx in range(len(doc)):
        page = doc[page_idx]
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img_bytes = pix.tobytes("png")
        images.append(img_bytes)
        log.debug("pdf_page_rendered", page=page_idx, size=len(img_bytes))

    doc.close()
    return images


def is_pdf(content_type: str, data: bytes) -> bool:
    return content_type == "application/pdf" or data[:4] == b"%PDF"
