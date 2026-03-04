"""API v1 routes — OCR sync/async, engines, formats, health."""
from __future__ import annotations

import asyncio
import uuid
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, HTTPException, Query, UploadFile
from fastapi import File as FastAPIFile

from app.api.v1.schemas import (
    EngineInfoSchema,
    HealthResponse,
    JobCreatedResponse,
    JobStatusResponse,
    OcrResponse,
    SupportedEnginesResponse,
    SupportedFormatsResponse,
)
from app.core.config import OcrEngineEnum, get_settings
from app.core.logging import get_logger
from app.domain.models import OcrResult
from app.infrastructure.job_store import get_job_store
from app.infrastructure.ocr.factory import list_all_engines
from app.services.ocr_service import run_ocr
from app.services.upload_validator import validate_upload

router = APIRouter()
log = get_logger(__name__)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _ocr_result_to_response(result: OcrResult) -> OcrResponse:
    from app.api.v1.schemas import BBoxSchema, BlockSchema, FieldSchema, PageMetaSchema
    return OcrResponse(
        engine=result.engine,
        text=result.text,
        blocks=[
            BlockSchema(
                text=b.text,
                bbox=BBoxSchema(x=b.bbox.x, y=b.bbox.y, w=b.bbox.w, h=b.bbox.h),
                confidence=b.confidence,
                page=b.page,
            )
            for b in result.blocks
        ],
        fields=[
            FieldSchema(key=f.key, value=f.value, confidence=f.confidence, source=f.source)
            for f in result.fields
        ],
        pages=[
            PageMetaSchema(page=p.page, width=p.width, height=p.height, warnings=p.warnings)
            for p in result.pages
        ],
        warnings=result.warnings,
    )


# ── Sync OCR ──────────────────────────────────────────────────────────────────

@router.post("/ocr", response_model=OcrResponse, summary="Synchronous OCR extraction")
async def ocr_sync(
    file: UploadFile = FastAPIFile(..., description="Image or PDF to process"),
    engine: Optional[OcrEngineEnum] = Query(None, description="OCR engine override"),
):
    data = await validate_upload(file)
    try:
        result = await run_ocr(data, file.content_type or "", engine)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail={"error": str(exc)}) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail={"error": str(exc)}) from exc
    return _ocr_result_to_response(result)


# ── Async jobs ────────────────────────────────────────────────────────────────

async def _process_job(job_id: str, file_bytes: bytes, content_type: str, engine: Optional[OcrEngineEnum]) -> None:
    store = get_job_store()
    await store.set_processing(job_id)
    try:
        result = await run_ocr(file_bytes, content_type, engine)
        await store.set_done(job_id, result)
    except Exception as exc:
        log.error("job_failed", job_id=job_id, error=str(exc))
        await store.set_error(job_id, str(exc))


@router.post("/ocr/jobs", response_model=JobCreatedResponse, status_code=202, summary="Submit async OCR job")
async def create_job(
    background_tasks: BackgroundTasks,
    file: UploadFile = FastAPIFile(...),
    engine: Optional[OcrEngineEnum] = Query(None),
):
    data = await validate_upload(file)
    job_id = str(uuid.uuid4())
    store = get_job_store()
    job = await store.create(job_id, file.filename or "upload", (engine or get_settings().OCR_ENGINE).value)
    background_tasks.add_task(_process_job, job_id, data, file.content_type or "", engine)
    log.info("job_created", job_id=job_id, engine=job.engine)
    return JobCreatedResponse(job_id=job_id, status=job.status)


@router.get("/ocr/jobs/{job_id}", response_model=JobStatusResponse, summary="Get async job status/result")
async def get_job(job_id: str):
    store = get_job_store()
    job = await store.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail={"error": "job_not_found", "job_id": job_id})
    return JobStatusResponse(
        job_id=job.id,
        status=job.status,
        filename=job.filename,
        engine=job.engine,
        created_at=job.created_at,
        updated_at=job.updated_at,
        result=_ocr_result_to_response(job.result) if job.result else None,
        error=job.error,
    )


# ── Engine info ───────────────────────────────────────────────────────────────

@router.get("/supported-engines", response_model=SupportedEnginesResponse, summary="List OCR engines availability")
async def supported_engines():
    cfg = get_settings()
    engines = list_all_engines()
    return SupportedEnginesResponse(
        engines=[EngineInfoSchema(name=e.name, available=e.available, reason=e.reason) for e in engines],
        active_engine=cfg.OCR_ENGINE.value,
    )


# ── Formats ───────────────────────────────────────────────────────────────────

@router.get("/supported-formats", response_model=SupportedFormatsResponse, summary="List supported file formats")
async def supported_formats():
    cfg = get_settings()
    return SupportedFormatsResponse(formats=cfg.ALLOWED_MIME_TYPES, max_size_mb=cfg.MAX_UPLOAD_SIZE_MB)


# ── Health ────────────────────────────────────────────────────────────────────

@router.get("/health", response_model=HealthResponse, summary="Health check")
async def health():
    cfg = get_settings()
    return HealthResponse(status="ok", version=cfg.APP_VERSION, engine=cfg.OCR_ENGINE.value)
