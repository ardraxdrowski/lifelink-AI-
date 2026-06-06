import logging
import redis
import time
from fastapi import Request
from fastapi.responses import JSONResponse
from config import settings

logger = logging.getLogger(__name__)
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


def _rate_limit(key: str, limit: int, window: int = 60) -> bool:
    try:
        now = time.time()
        pipe = redis_client.pipeline()
        pipe.zremrangebyscore(key, 0, now - window)
        pipe.zadd(key, {str(now): now})
        pipe.zcard(key)
        pipe.expire(key, window)
        results = pipe.execute()
        return results[2] <= limit
    except redis.RedisError as exc:
        if settings.is_production:
            raise
        if settings.APP_ENV != "development":
            raise
        logger.warning(
            "Rate limiter degraded (Redis unavailable); allowing request: %s",
            exc,
        )
        return True


async def rate_limit_middleware(request: Request, call_next):
    key = f"rate_limit:ip:{request.client.host}"
    if not _rate_limit(key, limit=settings.RATE_LIMIT_PER_MINUTE):
        return JSONResponse(status_code=429, content={"detail": "Too many requests."})
    return await call_next(request)


def sensitive_rate_limit(request: Request, user_id: str = None):
    identifier = user_id or request.client.host
    key = f"rate_limit:sensitive:{identifier}"
    if not _rate_limit(key, limit=settings.SENSITIVE_RATE_LIMIT_PER_MINUTE):
        from core.exceptions import RateLimitException
        raise RateLimitException()
