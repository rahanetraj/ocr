"""PyTesseract OCR engine implementation."""
from __future__ import annotations

import io
from typing import TYPE_CHECKING

from app.core.logging import get_logger
from app.domain.models import BoundingBox, OcrBlock, OcrResult, PageMeta
from app.infrastructure.ocr.base import EngineInfo, OcrEngine

log = get_logger(__name__)

if TYPE_CHECKING:
    pass


class PyTesseractEngine(OcrEngine):
    @property
    def name(self) -> str:
        return "pytesseract"

    def is_available(self) -> EngineInfo:
        try:
            import pytesseract  # noqa: F401
            from PIL import Image  # noqa: F401

            return EngineInfo(name=self.name, available=True)
        except ImportError as e:
            return EngineInfo(name=self.name, available=False, reason=str(e))

    async def extract(self, image_bytes: bytes, lang: str = "fra+eng") -> OcrResult:
        import pytesseract
        from PIL import Image

        image = Image.open(io.BytesIO(image_bytes))
        data = pytesseract.image_to_data(image, lang=lang, output_type=pytesseract.Output.DICT)
        full_text = pytesseract.image_to_string(image, lang=lang)

        blocks: list[OcrBlock] = []
        n = len(data["text"])
        for i in range(n):
            word = data["text"][i].strip()
            conf = int(data["conf"][i])
            if word and conf > 0:
                blocks.append(
                    OcrBlock(
                        text=word,
                        bbox=BoundingBox(
                            x=data["left"][i],
                            y=data["top"][i],
                            w=data["width"][i],
                            h=data["height"][i],
                        ),
                        confidence=conf / 100.0,
                    )
                )

        w, h = image.size
        return OcrResult(
            engine=self.name,
            text=full_text,
            blocks=blocks,
            pages=[PageMeta(page=0, width=w, height=h)],
        )
