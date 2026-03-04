"""Pydantic request/response schemas for the API layer."""
from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Shared sub-schemas ────────────────────────────────────────────────────────

class BBoxSchema(BaseModel):
    x: int
    y: int
    w: int
    h: int


class BlockSchema(BaseModel):
    text: str
    bbox: BBoxSchema
    confidence: float
    page: int = 0


class FieldSchema(BaseModel):
    key: str
    value: str
    confidence: float
    source: str


class PageMetaSchema(BaseModel):
    page: int
    width: int
    height: int
    warnings: list[str] = Field(default_factory=list)


# ── OCR Response ─────────────────────────────────────────────────────────────

class OcrResponse(BaseModel):
    engine: str
    text: str
    blocks: list[BlockSchema] = Field(default_factory=list)
    fields: list[FieldSchema] = Field(default_factory=list)
    pages: list[PageMetaSchema] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)


# ── Job schemas ───────────────────────────────────────────────────────────────

class JobCreatedResponse(BaseModel):
    job_id: str
    status: str
    message: str = "Job accepted"


class JobStatusResponse(BaseModel):
    job_id: str
    status: str
    filename: str
    engine: str
    created_at: str
    updated_at: str
    result: Optional[OcrResponse] = None
    error: Optional[str] = None


# ── Engine info ───────────────────────────────────────────────────────────────

class EngineInfoSchema(BaseModel):
    name: str
    available: bool
    reason: str = ""


class SupportedEnginesResponse(BaseModel):
    engines: list[EngineInfoSchema]
    active_engine: str


# ── Formats ───────────────────────────────────────────────────────────────────

class SupportedFormatsResponse(BaseModel):
    formats: list[str]
    max_size_mb: int


# ── Health ────────────────────────────────────────────────────────────────────

class HealthResponse(BaseModel):
    status: str
    version: str
    engine: str
