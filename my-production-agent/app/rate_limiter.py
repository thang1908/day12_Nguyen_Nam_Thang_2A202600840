import time
from uuid import uuid4

import redis
from fastapi import Depends, HTTPException, status

from .auth import verify_jwt
from .config import settings


r = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def check_rate_limit_for_user(user_id: str) -> dict:
    now = time.time()
    window_start = now - 60
    key = f"rate_limit:{user_id}"
    member = f"{now}:{uuid4().hex}"

    pipe = r.pipeline()
    pipe.zremrangebyscore(key, 0, window_start)
    pipe.zcard(key)
    pipe.zadd(key, {member: now})
    pipe.expire(key, 90)
    _, request_count, _, _ = pipe.execute()

    if request_count >= settings.rate_limit_per_minute:
        r.zrem(key, member)
        retry_after = 60
        oldest = r.zrange(key, 0, 0, withscores=True)
        if oldest:
            retry_after = max(1, int(oldest[0][1] + 60 - now) + 1)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail={
                "error": "Rate limit exceeded",
                "limit": settings.rate_limit_per_minute,
                "window_seconds": 60,
                "retry_after_seconds": retry_after,
            },
            headers={"Retry-After": str(retry_after)},
        )

    return {
        "limit": settings.rate_limit_per_minute,
        "remaining": settings.rate_limit_per_minute - request_count - 1,
        "window_seconds": 60,
    }


def check_rate_limit(user_id: str = Depends(verify_jwt)) -> dict:
    return check_rate_limit_for_user(user_id)
