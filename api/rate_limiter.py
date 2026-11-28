"""In-memory fixed-window rate limiting middleware.

Process-local only: counters reset on restart and are not shared across
workers. Client identity uses request.client.host (fine for local demos;
harden with trusted-proxy config before production use).
"""

from collections import defaultdict
import time

from fastapi import Request
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

DEFAULT_LIMIT = 10
DEFAULT_WINDOW = 60


class RateLimiterMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, limit: int = DEFAULT_LIMIT, window: int = DEFAULT_WINDOW):
        super().__init__(app)
        self.limit = limit
        self.window = window
        self.requests = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        now = time.time()
        key = request.client.host if request.client else "unknown"
        timestamps = self.requests[key]
        # Remove timestamps outside the window
        timestamps[:] = [ts for ts in timestamps if now - ts < self.window]
        if len(timestamps) >= self.limit:
            return JSONResponse(
                {
                    "error": "Rate limit exceeded",
                    "status_code": 429,
                },
                status_code=429,
            )
        timestamps.append(now)
        response = await call_next(request)
        return response
