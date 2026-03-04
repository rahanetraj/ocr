"""Pure domain models — no framework dependencies."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class JobStatus(str, Enum):
    pending = "pending"
    processing = "processing"
    done = "done"
    error = "error"


@dataclass
class BoundingBox:
    x: int
    y: int
    w: int
    h: int


@dataclass
class OcrBlock:
    text: str
    bbox: BoundingBox
    confidence: float
    page: int = 0


@dataclass
class OcrField:
    key: str
    value: str
    confidence: float
    source: str = "heuristic"  # "regex" | "template" | "heuristic"


@dataclass
class PageMeta:
    page: int
    width: int
    height: int
    warnings: list[str] = field(default_factory=list)


@dataclass
class OcrResult:
    engine: str
    text: str
    blocks: list[OcrBlock] = field(default_factory=list)
    fields: list[OcrField] = field(default_factory=list)
    pages: list[PageMeta] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    raw: dict[str, Any] = field(default_factory=dict)


@dataclass
class OcrJob:
    id: str
    status: JobStatus
    filename: str
    engine: str
    result: OcrResult | None = None
    error: str | None = None
    created_at: str = ""
    updated_at: str = ""
