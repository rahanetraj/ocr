"""OlmOCR engine — via OpenRouter API (multimodal LLM)."""
from __future__ import annotations

import base64

import httpx

from app.core.config import get_settings
from app.core.logging import get_logger
from app.domain.models import OcrResult, PageMeta
from app.infrastructure.ocr.base import EngineInfo, OcrEngine

log = get_logger(__name__)

_SYSTEM_PROMPT = (
    "You are an expert OCR system. Extract ALL text from the image exactly as it appears, "
    "preserving line breaks and structure. Return only the raw extracted text, nothing else."
)


class OlmocrEngine(OcrEngine):
    @property
    def name(self) -> str:
        return "olmocr"

    def is_available(self) -> EngineInfo:
        cfg = get_settings()
        if not cfg.OPENROUTER_API_KEY:
            return EngineInfo(
                name=self.name,
                available=False,
                reason="missing_openrouter_api_key",
            )
        return EngineInfo(name=self.name, available=True)

    async def extract(self, image_bytes: bytes, lang: str = "fra+eng") -> OcrResult:
        cfg = get_settings()
        if not cfg.OPENROUTER_API_KEY:
            raise ValueError("missing_openrouter_api_key")

        b64 = base64.b64encode(image_bytes).decode()
        payload = {
            "model": cfg.OPENROUTER_MODEL,
            "messages": [
                {"role": "system", "content": _SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                        {"type": "text", "text": "Extract all text from this image."},
                    ],
                },
            ],
        }

        headers = {
            "Authorization": f"Bearer {cfg.OPENROUTER_API_KEY}",
            "HTTP-Referer": "http://localhost:8000",
            "X-Title": "OCR Studio",
        }

        async with httpx.AsyncClient(timeout=60) as client:
            resp = await client.post(
                f"{cfg.OPENROUTER_BASE_URL}/chat/completions",
                json=payload,
                headers=headers,
            )
            try:
                resp.raise_for_status()
            except httpx.HTTPStatusError as e:
                log.error("olmocr_api_error", status=resp.status_code, body=resp.text)
                raise

        data = resp.json()
        text = data["choices"][0]["message"]["content"]
        log.info("olmocr_success", chars=len(text))
        return OcrResult(engine=self.name, text=text, pages=[PageMeta(page=0, width=0, height=0)])
