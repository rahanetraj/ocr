"""Simple in-memory rate limiter middleware."""
import time
from collections import defaultdict, deque
from typing import Callable

from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import get_settings
from app.core.logging import get_logger

log = get_logger(__name__)
_buckets: dict[str, deque] = defaultdict(deque)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        cfg = get_settings()
        ip = request.client.host if request.client else "unknown"
        now = time.monotonic()
        window = cfg.RATE_LIMIT_WINDOW_SECONDS
        limit = cfg.RATE_LIMIT_REQUESTS

        bucket = _buckets[ip]
        # Evict old requests outside window
        while bucket and bucket[0] < now - window:
            bucket.popleft()

        if len(bucket) >= limit:
            log.warning("rate_limit_exceeded", ip=ip)
            return JSONResponse(
                status_code=429,
                content={"detail": "rate_limit_exceeded", "retry_after": window},
            )

        bucket.append(now)
        return await call_next(request)
