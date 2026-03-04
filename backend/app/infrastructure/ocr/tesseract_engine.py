"""Tesseract CLI OCR engine implementation."""
from __future__ import annotations

import asyncio
import shutil
import tempfile
from pathlib import Path

from app.core.logging import get_logger
from app.domain.models import BoundingBox, OcrBlock, OcrResult, PageMeta
from app.infrastructure.ocr.base import EngineInfo, OcrEngine

log = get_logger(__name__)


class TesseractCliEngine(OcrEngine):
    @property
    def name(self) -> str:
        return "tesseract"

    def is_available(self) -> EngineInfo:
        bin_path = shutil.which("tesseract")
        if bin_path:
            return EngineInfo(name=self.name, available=True)
        return EngineInfo(name=self.name, available=False, reason="tesseract binary not found in PATH")

    async def extract(self, image_bytes: bytes, lang: str = "fra+eng") -> OcrResult:
        with tempfile.TemporaryDirectory() as tmpdir:
            img_path = Path(tmpdir) / "input.png"
            img_path.write_bytes(image_bytes)
            out_base = Path(tmpdir) / "out"

            proc = await asyncio.create_subprocess_exec(
                "tesseract", str(img_path), str(out_base),
                "-l", lang, "tsv",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            _, stderr = await proc.communicate()
            if proc.returncode != 0:
                raise RuntimeError(f"tesseract failed: {stderr.decode()}")

            tsv_path = out_base.with_suffix(".tsv")
            return self._parse_tsv(tsv_path, image_bytes)

    def _parse_tsv(self, tsv_path: Path, image_bytes: bytes) -> OcrResult:
        from PIL import Image
        import io

        lines = tsv_path.read_text(encoding="utf-8").splitlines()
        blocks: list[OcrBlock] = []
        full_words: list[str] = []

        for line in lines[1:]:  # skip header
            parts = line.split("\t")
            if len(parts) < 12:
                continue
            text = parts[11].strip()
            conf_s = parts[10]
            if not text or conf_s == "-1":
                continue
            try:
                conf = int(conf_s) / 100.0
                x, y, w, h = int(parts[6]), int(parts[7]), int(parts[8]), int(parts[9])
            except ValueError:
                continue
            blocks.append(OcrBlock(text=text, bbox=BoundingBox(x=x, y=y, w=w, h=h), confidence=conf))
            full_words.append(text)

        img = Image.open(io.BytesIO(image_bytes))
        iw, ih = img.size
        return OcrResult(
            engine=self.name,
            text=" ".join(full_words),
            blocks=blocks,
            pages=[PageMeta(page=0, width=iw, height=ih)],
        )
