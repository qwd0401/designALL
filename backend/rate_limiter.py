"""In-memory rate limiter using sliding window per IP address."""

import time
from collections import defaultdict
from typing import Dict, List
from fastapi import Request, HTTPException
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response, JSONResponse


# Configurable limits per endpoint group
RATE_LIMITS: Dict[str, Dict[str, int]] = {
    # "endpoint_pattern": {"max_requests": N, "window_seconds": S}
    "/api/sessions/*/generate": {"max_requests": 10, "window_seconds": 60},
    "/api/sessions/*/generate-batch": {"max_requests": 5, "window_seconds": 60},
    "/api/sessions/*/variants": {"max_requests": 5, "window_seconds": 60},
    "/api/sessions/*/remix": {"max_requests": 10, "window_seconds": 60},
    "/api/sessions/*/style-transfer": {"max_requests": 10, "window_seconds": 60},
    "/api/enhance-prompt": {"max_requests": 20, "window_seconds": 60},
}

# Global fallback limit for all other endpoints
GLOBAL_LIMIT = {"max_requests": 60, "window_seconds": 60}

# Cleanup interval: remove stale entries every N seconds
CLEANUP_INTERVAL = 300  # 5 minutes


class RateLimiter:
    """Sliding window rate limiter that tracks requests per IP."""

    def __init__(self):
        # {ip: {pattern: [timestamp, ...]}}
        self._requests: Dict[str, Dict[str, List[float]]] = defaultdict(lambda: defaultdict(list))
        self._last_cleanup = time.time()

    def _cleanup(self):
        """Remove expired timestamps to prevent memory leaks."""
        now = time.time()
        if now - self._last_cleanup < CLEANUP_INTERVAL:
            return
        self._last_cleanup = now
        cutoff = now - 60  # Remove entries older than the longest window
        ips_to_remove = []
        for ip, patterns in self._requests.items():
            patterns_to_remove = []
            for pattern, timestamps in patterns.items():
                self._requests[ip][pattern] = [t for t in timestamps if t > cutoff]
                if not self._requests[ip][pattern]:
                    patterns_to_remove.append(pattern)
            for p in patterns_to_remove:
                del self._requests[ip][p]
            if not self._requests[ip]:
                ips_to_remove.append(ip)
        for ip in ips_to_remove:
            del self._requests[ip]

    def _match_pattern(self, path: str) -> str:
        """Match a request path to a rate limit pattern."""
        for pattern in RATE_LIMITS:
            # Convert wildcard pattern to match
            prefix = pattern.split("*")[0]
            if path.startswith(prefix):
                return pattern
        return "__global__"

    def check(self, ip: str, path: str) -> tuple[bool, int, int]:
        """
        Check if request is allowed.

        Returns: (allowed, retry_after, remaining)
        """
        self._cleanup()

        pattern = self._match_pattern(path)
        now = time.time()

        if pattern == "__global__":
            config = GLOBAL_LIMIT
        else:
            config = RATE_LIMITS[pattern]

        max_requests = config["max_requests"]
        window = config["window_seconds"]
        cutoff = now - window

        # Filter to requests within the window
        timestamps = self._requests[ip][pattern]
        self._requests[ip][pattern] = [t for t in timestamps if t > cutoff]
        timestamps = self._requests[ip][pattern]

        if len(timestamps) >= max_requests:
            # Calculate retry-after from the oldest request in window
            oldest = timestamps[0]
            retry_after = int(oldest + window - now) + 1
            return False, retry_after, 0

        # Allow the request
        self._requests[ip][pattern].append(now)
        remaining = max_requests - len(self._requests[ip][pattern])
        return True, 0, remaining


# Global singleton
rate_limiter = RateLimiter()


def get_client_ip(request: Request) -> str:
    """Extract client IP, respecting X-Forwarded-For for proxied setups."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


class RateLimitMiddleware(BaseHTTPMiddleware):
    """FastAPI middleware that enforces rate limits on all API endpoints."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        # Only rate-limit API endpoints
        if not request.url.path.startswith("/api/"):
            return await call_next(request)

        # Skip rate limiting for read-only endpoints
        if request.method == "GET":
            return await call_next(request)

        ip = get_client_ip(request)
        path = request.url.path

        allowed, retry_after, remaining = rate_limiter.check(ip, path)

        if not allowed:
            return JSONResponse(
                status_code=429,
                content={
                    "detail": "Too many requests. Please wait before trying again.",
                    "retry_after": retry_after
                },
                headers={
                    "Retry-After": str(retry_after),
                    "X-RateLimit-Remaining": "0"
                }
            )

        response = await call_next(request)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response
