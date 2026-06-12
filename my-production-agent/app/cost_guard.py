from datetime import datetime, timezone

import redis
from fastapi import Depends, HTTPException, status

from .auth import verify_jwt
from .config import settings


PRICE_PER_1K_INPUT_TOKENS = 0.00015
PRICE_PER_1K_OUTPUT_TOKENS = 0.0006

r = redis.Redis.from_url(settings.redis_url, decode_responses=True)


def estimate_cost(input_tokens: int = 0, output_tokens: int = 0) -> float:
    input_cost = (input_tokens / 1000) * PRICE_PER_1K_INPUT_TOKENS
    output_cost = (output_tokens / 1000) * PRICE_PER_1K_OUTPUT_TOKENS
    return round(input_cost + output_cost, 8)


def _month_key(user_id: str) -> str:
    month = datetime.now(timezone.utc).strftime("%Y-%m")
    return f"budget:{user_id}:{month}"


def get_spend(user_id: str) -> float:
    return float(r.get(_month_key(user_id)) or 0)


def check_budget_for_user(user_id: str) -> dict:
    spent = get_spend(user_id)
    if spent >= settings.monthly_budget_usd:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "Monthly budget exceeded",
                "spent_usd": round(spent, 6),
                "budget_usd": settings.monthly_budget_usd,
            },
        )
    return {
        "spent_usd": round(spent, 6),
        "budget_usd": settings.monthly_budget_usd,
        "remaining_usd": round(settings.monthly_budget_usd - spent, 6),
    }


def check_budget(user_id: str = Depends(verify_jwt)) -> dict:
    return check_budget_for_user(user_id)


def record_usage(user_id: str, input_tokens: int, output_tokens: int) -> dict:
    cost = estimate_cost(input_tokens, output_tokens)
    key = _month_key(user_id)
    spent = r.incrbyfloat(key, cost)
    r.expire(key, 32 * 24 * 60 * 60)

    if spent > settings.monthly_budget_usd:
        raise HTTPException(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            detail={
                "error": "Monthly budget exceeded",
                "spent_usd": round(spent, 6),
                "budget_usd": settings.monthly_budget_usd,
            },
        )

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost_usd": cost,
        "spent_usd": round(spent, 6),
        "remaining_usd": round(settings.monthly_budget_usd - spent, 6),
    }
