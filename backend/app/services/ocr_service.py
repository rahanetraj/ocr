"""Core OCR orchestration service."""
from __future__ import annotations

from app.core.config import OcrEngineEnum, get_settings
from app.core.logging import get_logger
from app.domain.models import OcrResult
from app.infrastructure.ocr.base import OcrEngine
from app.infrastructure.ocr.factory import get_engine
from app.infrastructure.preprocessing.image_processor import preprocess
from app.services.field_extractor import extract_fields
from app.services.pdf_service import is_pdf, pdf_to_images

log = get_logger(__name__)


async def run_ocr(
    file_bytes: bytes,
    content_type: str,
    engine_name: OcrEngineEnum | None = None,
) -> OcrResult:
    """Full pipeline: pdf→images → preprocess → OCR → field extraction."""
    cfg = get_settings()
    engine: OcrEngine = get_engine(engine_name)
    lang = cfg.OCR_LANG

    # 1. Convert PDF to page images
    if is_pdf(content_type, file_bytes):
        pages_bytes = pdf_to_images(file_bytes)
        log.info("pdf_converted", pages=len(pages_bytes), engine=engine.name)
    else:
        pages_bytes = [file_bytes]

    # 2. Preprocess + OCR each page
    all_results: list[OcrResult] = []
    for idx, page_bytes in enumerate(pages_bytes):
        try:
            preprocessed = preprocess(page_bytes)
        except Exception as exc:
            log.warning("preprocess_failed", page=idx, error=str(exc))
            preprocessed = page_bytes  # fallback to raw

        page_result = await engine.extract(preprocessed, lang=lang)
        # Tag page index on blocks
        for block in page_result.blocks:
            block.page = idx
        if page_result.pages:
            page_result.pages[0].page = idx
        all_results.append(page_result)

    # 3. Merge multi-page results
    merged = _merge_results(all_results, engine.name)

    # 4. Field extraction
    merged.fields = extract_fields(merged)
    log.info("ocr_done", engine=engine.name, chars=len(merged.text), fields=len(merged.fields))
    return merged


def _merge_results(results: list[OcrResult], engine: str) -> OcrResult:
    if len(results) == 1:
        return results[0]
    combined_text = "\n\n--- Page Break ---\n\n".join(r.text for r in results)
    all_blocks = [b for r in results for b in r.blocks]
    all_pages = [p for r in results for p in r.pages]
    all_warnings = [w for r in results for w in r.warnings]
    return OcrResult(engine=engine, text=combined_text, blocks=all_blocks, pages=all_pages, warnings=all_warnings)
