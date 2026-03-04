"""OCR engine interface (Strategy pattern)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from app.domain.models import OcrResult


@dataclass
class EngineInfo:
    name: str
    available: bool
    reason: str = ""


class OcrEngine(ABC):
    """Abstract OCR engine — all implementations must satisfy this interface."""

    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def is_available(self) -> EngineInfo: ...

    @abstractmethod
    async def extract(self, image_bytes: bytes, lang: str = "fra+eng") -> OcrResult: ...
