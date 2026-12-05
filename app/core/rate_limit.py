"""Redis-backed fixed-window rate limiter, exposed as a FastAPI dependency."""
from fastapi import Request

from app.core.config import settings
from app.core.exceptions import RateLimitError
from app.core.redis import redis_client


def _client_key(request: Request) -> str:
    # Prefer the authenticated user; fall back to the originating IP.
    user_id = getattr(request.state, "user_id", None)
    if user_id:
        return f"user:{user_id}"
    forwarded = request.headers.get("x-forwarded-for")
    ip = forwarded.split(",")[0].strip() if forwarded else request.client.host
    return f"ip:{ip}"


class RateLimiter:
    """Callable dependency limiting requests within a rolling fixed window.

    A per-endpoint limiter can be created with custom bounds:
        Depends(RateLimiter(times=5, seconds=60))
    """

    def __init__(self, times: int | None = None, seconds: int | None = None):
        self.times = times or settings.RATE_LIMIT_REQUESTS
        self.seconds = seconds or settings.RATE_LIMIT_WINDOW_SECONDS

    async def __call__(self, request: Request) -> None:
        identifier = _client_key(request)
        key = f"ratelimit:{request.url.path}:{identifier}"

        current = await redis_client.incr(key)
        if current == 1:
            await redis_client.expire(key, self.seconds)

        if current > self.times:
            ttl = await redis_client.ttl(key)
            raise RateLimitError(
                f"Rate limit exceeded. Try again in {max(ttl, 1)} seconds."
            )
