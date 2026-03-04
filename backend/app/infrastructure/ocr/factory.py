"""OCR Engine Factory — Strategy pattern, switchable via config."""
from __future__ import annotations

from app.core.config import OcrEngineEnum, get_settings
from app.core.logging import get_logger
from app.infrastructure.ocr.base import EngineInfo, OcrEngine
from app.infrastructure.ocr.olmocr_engine import OlmocrEngine
from app.infrastructure.ocr.paddle_engine import PaddleOcrEngine
from app.infrastructure.ocr.pytesseract_engine import PyTesseractEngine
from app.infrastructure.ocr.tesseract_engine import TesseractCliEngine

log = get_logger(__name__)

_ENGINE_MAP: dict[OcrEngineEnum, type[OcrEngine]] = {
    OcrEngineEnum.paddle: PaddleOcrEngine,
    OcrEngineEnum.tesseract: TesseractCliEngine,
    OcrEngineEnum.pytesseract: PyTesseractEngine,
    OcrEngineEnum.olmocr: OlmocrEngine,
}


def get_engine(engine: OcrEngineEnum | None = None) -> OcrEngine:
    """Return the requested engine, falling back automatically: Paddle -> Tesseract -> others."""
    cfg = get_settings()
    requested = engine or cfg.OCR_ENGINE
    
    # Priority order for fallback:
    # 1. The engine specifically requested by user or config
    # 2. PaddleOCR (high accuracy, often pip-installable)
    # 3. Tesseract (fallback of fallback)
    # 4. Any other engine defined in the enum
    tried_order = [requested]
    if OcrEngineEnum.paddle not in tried_order:
        tried_order.append(OcrEngineEnum.paddle)
    if OcrEngineEnum.tesseract not in tried_order:
        tried_order.append(OcrEngineEnum.tesseract)
    
    for eng_enum in OcrEngineEnum:
        if eng_enum not in tried_order:
            tried_order.append(eng_enum)

    errors = []
    for target in tried_order:
        try:
            instance = _ENGINE_MAP[target]()
            info = instance.is_available()
            if info.available:
                if target != requested:
                    log.info("engine_auto_fallback", requested=requested, active=target)
                return instance
            errors.append(f"{target.value}: {info.reason}")
        except Exception as e:
            errors.append(f"{target.value}: Init error ({str(e)})")

    raise RuntimeError(
        f"Aucun moteur OCR disponible. Tentés: {', '.join(errors)}. "
        "Veuillez installer Tesseract, PaddleOCR ou configurer OlmOCR."
    )


def list_all_engines() -> list[EngineInfo]:
    return [cls().is_available() for cls in _ENGINE_MAP.values()]
