"""Async OCR pipeline test."""
from __future__ import annotations

import asyncio
import io
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.fixture
def sample_png() -> bytes:
    """Minimal 1x1 white PNG."""
    from PIL import Image
    buf = io.BytesIO()
    Image.new("RGB", (100, 100), color=(255, 255, 255)).save(buf, format="PNG")
    return buf.getvalue()


@pytest.mark.asyncio
async def test_health(sample_png):
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/v1/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_supported_engines():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/v1/supported-engines")
    assert resp.status_code == 200
    data = resp.json()
    assert "engines" in data
    assert "active_engine" in data


@pytest.mark.asyncio
async def test_ocr_unsupported_type():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/v1/ocr",
            files={"file": ("test.exe", b"fake", "application/octet-stream")},
        )
    assert resp.status_code == 415


@pytest.mark.asyncio
async def test_ocr_empty_file():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.post(
            "/v1/ocr",
            files={"file": ("test.png", b"", "image/png")},
        )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_job_not_found():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        resp = await client.get("/v1/ocr/jobs/nonexistent-id-12345")
    assert resp.status_code == 404
