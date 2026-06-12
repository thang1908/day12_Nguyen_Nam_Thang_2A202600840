"""Simple monthly budget protection for LLM calls."""
import time

from fastapi import HTTPException

from app.config import settings


_monthly_cost = 0.0
_cost_reset_month = time.strftime("%Y-%m")


def check_and_record_cost(input_tokens: int, output_tokens: int):
    global _monthly_cost, _cost_reset_month
    month = time.strftime("%Y-%m")
    if month != _cost_reset_month:
        _monthly_cost = 0.0
        _cost_reset_month = month
    if _monthly_cost >= settings.monthly_budget_usd:
        raise HTTPException(503, "Monthly budget exhausted. Try next month.")
    cost = (input_tokens / 1000) * 0.00015 + (output_tokens / 1000) * 0.0006
    _monthly_cost += cost


def get_cost_metrics() -> dict:
    return {
        "monthly_cost_usd": round(_monthly_cost, 4),
        "monthly_budget_usd": settings.monthly_budget_usd,
        "budget_used_pct": round(_monthly_cost / settings.monthly_budget_usd * 100, 1),
    }
