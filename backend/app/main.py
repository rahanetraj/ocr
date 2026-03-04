"""FastAPI application entry point."""
from __future__ import annotations

import os

# -- PaddlePaddle Compatibility Flags --
# Must be set before any Paddle-related imports to prevent runtime errors
os.environ["FLAGS_enable_pir_api"] = "0"
os.environ["FLAGS_use_onednn"] = "0"
os.environ["FLAGS_use_mkldnn"] = "0"

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.routes import router as v1_router
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.core.security import RateLimitMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    cfg = get_settings()
    configure_logging(debug=cfg.DEBUG)
    log = get_logger("startup")
    log.info("ocr_studio_starting", engine=cfg.OCR_ENGINE.value, version=cfg.APP_VERSION)
    yield
    log.info("ocr_studio_shutdown")


def create_app() -> FastAPI:
    cfg = get_settings()

    app = FastAPI(
        title=cfg.APP_NAME,
        version=cfg.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cfg.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Rate limiting
    app.add_middleware(RateLimitMiddleware)

    # Routes
    app.include_router(v1_router, prefix="/v1", tags=["ocr"])

    # Root redirect to docs
    @app.get("/", include_in_schema=False)
    async def root():
        from fastapi.responses import RedirectResponse
        return RedirectResponse(url="/docs")

    return app


app = create_app()
