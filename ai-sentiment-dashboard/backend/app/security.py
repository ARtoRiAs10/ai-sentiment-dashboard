"""API-key auth + rate limiting (same pattern as our other services)."""

from __future__ import annotations

import hmac
import threading
import time

from fastapi import HTTPException, Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from app.core.config import settings

_UNAUTHORIZED = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key"
)


async def require_api_key(request: Request) -> None:
    if not settings.API_KEY:
        return  # dev open mode (production startup blocked by config validator)
    if not hmac.compare_digest(request.headers.get("x-api-key", ""), settings.API_KEY):
        raise _UNAUTHORIZED


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Fixed-window counters: global bucket + stricter 'analyze' bucket."""

    LIMITS = {"global": 120, "analyze": 30}

    def __init__(self, app):
        super().__init__(app)
        self._lock = threading.Lock()
        self._hits: dict[tuple[str, str], tuple[float, int]] = {}

    @staticmethod
    def _key(request: Request) -> str:
        forwarded = request.headers.get("x-forwarded-for", "")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return request.client.host if request.client else "unknown"

    def _check(self, bucket: str, client: str) -> bool:
        limit = self.LIMITS[bucket]
        now = time.time()
        with self._lock:
            start, count = self._hits.get((bucket, client), (now, 0))
            if now - start >= 60:
                start, count = now, 0
            count += 1
            self._hits[(bucket, client)] = (start, count)
        return count <= limit

    async def dispatch(self, request, call_next):
        if not settings.RATE_LIMIT_ENABLED or request.url.path == "/health":
            return await call_next(request)
        client = self._key(request)
        bucket = "analyze" if "/analyze" in request.url.path else "global"
        if not self._check("global", client) or not self._check(bucket, client):
            return JSONResponse(
                {"detail": "Too many requests"},
                status_code=429,
                headers={"Retry-After": "60"},
            )
        return await call_next(request)
