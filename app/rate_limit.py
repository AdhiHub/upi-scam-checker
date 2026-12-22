"""A minimal in-memory sliding-window rate limiter.

Good enough for a small single-process deployment. Swap for a Redis-backed
limiter (e.g. `slowapi` with a Redis backend) before running multiple workers.
"""

from __future__ import annotations

import time
from collections import defaultdict, deque

from fastapi import HTTPException, Request, status


class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = time.monotonic()
        hits = self._hits[key]
        while hits and now - hits[0] > self.window_seconds:
            hits.popleft()
        if len(hits) >= self.max_requests:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests. Please slow down and try again shortly.",
            )
        hits.append(now)


report_limiter = RateLimiter(max_requests=5, window_seconds=60)
check_limiter = RateLimiter(max_requests=30, window_seconds=60)


def client_key(request: Request) -> str:
    # Behind a reverse proxy, prefer the forwarded header; fall back to the socket peer.
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"
