"""PaddleOCR engine implementation."""
from __future__ import annotations

import io

from app.core.logging import get_logger
from app.domain.models import BoundingBox, OcrBlock, OcrResult, PageMeta
from app.infrastructure.ocr.base import EngineInfo, OcrEngine

log = get_logger(__name__)


class PaddleOcrEngine(OcrEngine):
    _instance = None

    @property
    def name(self) -> str:
        return "paddle"

    def is_available(self) -> EngineInfo:
        try:
            import paddleocr  # noqa: F401
            import paddle  # noqa: F401
            return EngineInfo(name=self.name, available=True)
        except ImportError as e:
            return EngineInfo(name=self.name, available=False, reason=str(e))

    def _get_ocr(self):
        if self._instance is None:
            from paddleocr import PaddleOCR
            # Fixed for PaddleOCR 3.4 compatibility:
            # - Removed show_log=False (unsupported)
            # - Changed use_angle_cls=True to use_textline_orientation=True
            PaddleOcrEngine._instance = PaddleOCR(use_textline_orientation=True, lang="fr")
        return self._instance

    async def extract(self, image_bytes: bytes, lang: str = "fra+eng") -> OcrResult:
        import numpy as np
        from PIL import Image
        import paddleocr
        import paddle
        import paddlex

        log.debug("paddle_engine_versions", 
                  paddleocr=getattr(paddleocr, "__version__", "unknown"),
                  paddlex=getattr(paddlex, "__version__", "unknown"),
                  paddle=getattr(paddle, "__version__", "unknown"))

        try:
            ocr = self._get_ocr()
            image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
            img_np = np.array(image)

            # Try calling without explicit cls=True first (fixed version)
            # If it still fails with "unexpected argument cls", it might be internal to the library
            try:
                result = ocr.ocr(img_np)
            except TypeError as te:
                if "cls" in str(te):
                    log.warning("paddle_ocr_api_mismatch_trying_fallback", error=str(te))
                    # Fallback: some versions might require different arguments or have internal bugs
                    # In some cases, calling predict() directly if it's a paddlex pipeline
                    if hasattr(ocr, "predict"):
                         result = ocr.predict(img_np)
                    else:
                         raise
                else:
                    raise

            blocks: list[OcrBlock] = []
            words: list[str] = []

            # Handle different return formats (list of list of lists vs just list)
            if result and isinstance(result, list):
                # Flatten if it's multi-page style result but we only have one image
                # PaddleOCR result: [ [[box, [text, conf]], ...], [...] ]
                for page_result in result:
                    if not page_result: continue
                    # Some versions return page_result as a dict or a list directly
                    for line in page_result:
                        try:
                            box, (text, conf) = line
                            xs = [p[0] for p in box]
                            ys = [p[1] for p in box]
                            x, y = int(min(xs)), int(min(ys))
                            w, h = int(max(xs) - x), int(max(ys) - y)
                            blocks.append(OcrBlock(text=text, bbox=BoundingBox(x=x, y=y, w=w, h=h), confidence=float(conf)))
                            words.append(text)
                        except (ValueError, TypeError):
                            continue

            w, h = image.size
            return OcrResult(
                engine=self.name,
                text="\n".join(words),
                blocks=blocks,
                pages=[PageMeta(page=0, width=w, height=h)],
            )
        except Exception as e:
            log.error("paddle_extraction_failed", error=str(e), type=type(e).__name__)
            return OcrResult(engine=self.name, text="", blocks=[], pages=[], warnings=[f"Paddle error: {str(e)}"])
