"""Field extraction — regex templates + heuristic layout analysis."""
from __future__ import annotations

import re
from dataclasses import dataclass

from app.domain.models import OcrField, OcrResult

# ── Regex patterns ────────────────────────────────────────────────────────────

_PATTERNS: list[tuple[str, str, float]] = [
    # (field_key, regex_pattern, base_confidence)
    ("cin_number",    r"\b(\d{3}\s?\d{3}\s?\d{3}\s?\d{3})\b",           0.95),
    ("cin_number",    r"\b([A-Z]{1,2}\s?\d{6,9})\b",                     0.90),
    ("nom",           r"(?:nom\s*[:\-]?\s*)([A-ZÀÂÉÊÈÙÎ][A-ZÀÂÉÊÈÙÎa-zàâéêèùî\-']+)", 0.80),
    ("prenom",        r"(?:pr[eé]nom\s*[:\-]?\s*)([A-ZÀÂÉÊÈÙÎ][a-zàâéêèùî\-']+)", 0.80),
    ("date_naissance",r"\b(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})\b",     0.85),
    ("lieu_naissance",r"(?:n[eé]\s*(?:le|à)?\s*(?:\d[\d\-\/]*\s*)?)(?:à|a)\s+([A-ZÀÂÉÊÈÙÎ][^\n,]{2,30})", 0.70),
    ("adresse",       r"(?:adresse?|domicile)\s*[:\-]?\s*(.+?)(?:\n|$)", 0.75),
    ("nationalite",   r"(?:nationalit[eé])\s*[:\-]?\s*([A-Za-zàâéêèùî\s]+)", 0.75),
    ("date_expiration", r"(?:expire|expir[ae]tion|valable jusqu|valid until)[^\d]*(\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{4})", 0.88),
    ("mrz_line",      r"([A-Z0-9<]{30,44})", 0.92),
    ("email",         r"\b([a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,})\b", 0.95),
    ("phone",         r"\b(\+?[\d\s\-\(\)]{8,15})\b", 0.70),
]


def extract_fields(result: OcrResult) -> list[OcrField]:
    """Run regex + heuristic extraction over full OCR text."""
    text = result.text
    fields: list[OcrField] = []
    seen: set[str] = set()

    for key, pattern, base_conf in _PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
        if match:
            value = match.group(1).strip()
            dedup_key = f"{key}:{value.lower()}"
            if dedup_key in seen:
                continue
            seen.add(dedup_key)
            # Boost confidence if block also confirmed value
            block_conf = _block_confidence(value, result)
            confidence = min(0.99, (base_conf + block_conf) / 2) if block_conf else base_conf
            fields.append(OcrField(key=key, value=value, confidence=confidence, source="regex"))

    return fields


def _block_confidence(value: str, result: OcrResult) -> float | None:
    """Return average block confidence for text matching value."""
    value_words = set(value.lower().split())
    matching = [b for b in result.blocks if b.text.lower() in value_words]
    if not matching:
        return None
    return sum(b.confidence for b in matching) / len(matching)
