import hashlib
import math
import os
import threading
import time
from collections import deque

from fastapi import Depends, HTTPException, Request, status


class SlidingWindowRateLimiter:
    """In-memory sliding-window rate limiter keyed by caller identifier."""

    def __init__(self) -> None:
        self._buckets: dict[str, deque[float]] = {}
        self._lock = threading.Lock()

    def check(self, key: str, limit: int, window_seconds: int) -> tuple[bool, int]:
        """Return (allowed, retry_after_seconds) for the given key."""
        now = time.monotonic()
        cutoff = now - window_seconds

        with self._lock:
            bucket = self._buckets.get(key)
            if bucket is None:
                bucket = deque()
                self._buckets[key] = bucket

            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= limit:
                retry_after = max(1, math.ceil(window_seconds - (now - bucket[0])))
                return False, retry_after

            bucket.append(now)
            return True, 0

    def reset(self) -> None:
        """Clear all recorded rate-limit buckets (useful for tests)."""
        with self._lock:
            self._buckets.clear()


rate_limiter = SlidingWindowRateLimiter()


def _caller_key(request: Request) -> str:
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer ") and len(auth) > 7:
        digest = hashlib.sha256(auth[7:].encode("utf-8")).hexdigest()[:16]
        return f"tok:{digest}"

    forwarded_for = request.headers.get("x-forwarded-for", "")
    if forwarded_for:
        client_ip = forwarded_for.split(",")[0].strip()
        if client_ip:
            return f"ip:{client_ip}"

    client_host = request.client.host if request.client else "unknown"
    return f"ip:{client_host}"


def rate_limit_dependency(
    scope: str,
    limit_env: str,
    default_limit: int,
    window_seconds: int = 60,
):
    """Build a FastAPI dependency that enforces a per-caller sliding-window limit."""

    async def _enforce_rate_limit(request: Request) -> None:
        raw_limit = os.environ.get(limit_env, str(default_limit)).strip()
        try:
            limit = int(raw_limit)
        except ValueError:
            limit = default_limit

        if limit <= 0:
            return

        key = f"{scope}:{_caller_key(request)}"
        allowed, retry_after = rate_limiter.check(key, limit=limit, window_seconds=window_seconds)
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Rate limit exceeded. Please try again later.",
                headers={"Retry-After": str(retry_after)},
            )

    return _enforce_rate_limit


chat_rate_limit = rate_limit_dependency(
    scope="chat",
    limit_env="RATE_LIMIT_CHAT_PER_MINUTE",
    default_limit=20,
)

api_rate_limit = rate_limit_dependency(
    scope="api",
    limit_env="RATE_LIMIT_API_PER_MINUTE",
    default_limit=120,
)
