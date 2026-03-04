"""Application configuration — single source of truth."""
from enum import Enum
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class OcrEngineEnum(str, Enum):
    paddle = "paddle"
    tesseract = "tesseract"
    pytesseract = "pytesseract"
    olmocr = "olmocr"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    APP_NAME: str = "OCR Studio"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # OCR
    OCR_ENGINE: OcrEngineEnum = OcrEngineEnum.tesseract
    OCR_FALLBACK_ENGINE: OcrEngineEnum = OcrEngineEnum.tesseract
    OCR_LANG: str = "fra+eng"

    # OpenRouter (OlmOCR)
    OPENROUTER_API_KEY: str = ""
    OPENROUTER_MODEL: str = "allenai/olmocr-7b-0225-preview"
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"

    # Upload
    MAX_UPLOAD_SIZE_MB: int = 20
    ALLOWED_MIME_TYPES: list[str] = [
        "image/jpeg",
        "image/png",
        "image/webp",
        "image/tiff",
        "application/pdf",
    ]

    # Rate limiting
    RATE_LIMIT_REQUESTS: int = 30
    RATE_LIMIT_WINDOW_SECONDS: int = 60

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:3000", "http://frontend:3000"]

    @property
    def max_upload_bytes(self) -> int:
        return self.MAX_UPLOAD_SIZE_MB * 1024 * 1024


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
