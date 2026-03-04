"""Upload validation — MIME type + size guards."""
from __future__ import annotations

from fastapi import HTTPException, UploadFile

from app.core.config import get_settings
from app.core.logging import get_logger

log = get_logger(__name__)


async def validate_upload(file: UploadFile) -> bytes:
    """Read, validate type and size. Returns raw bytes."""
    cfg = get_settings()

    if file.content_type not in cfg.ALLOWED_MIME_TYPES:
        raise HTTPException(
            status_code=415,
            detail={
                "error": "unsupported_media_type",
                "accepted": cfg.ALLOWED_MIME_TYPES,
                "received": file.content_type,
            },
        )

    data = await file.read()

    if len(data) > cfg.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail={
                "error": "file_too_large",
                "max_mb": cfg.MAX_UPLOAD_SIZE_MB,
                "received_bytes": len(data),
            },
        )

    if len(data) == 0:
        raise HTTPException(status_code=400, detail={"error": "empty_file"})

    log.info("upload_validated", filename=file.filename, size=len(data), content_type=file.content_type)
    return data
