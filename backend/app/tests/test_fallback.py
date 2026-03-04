from __future__ import annotations
import pytest
from app.core.config import OcrEngineEnum
from app.infrastructure.ocr.factory import get_engine

def test_engine_fallback_to_paddle():
    """
    Since Tesseract is missing on this host, get_engine(tesseract) 
    should automatically fallback to paddle if paddle is available.
    """
    engine = get_engine(OcrEngineEnum.tesseract)
    # It should NOT be TesseractCliEngine because it's missing
    assert engine.name == "paddle"
    assert engine.is_available().available is True
