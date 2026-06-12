from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone

import redis
from fastapi import APIRouter, Depends, HTTPException, Request, status

from .auth import create_access_token, verify_jwt
from .config import settings
from .cost_guard import check_budget_for_user, get_spend, record_usage
from .db import authenticate_user, create_user, ping_db
from .model import ModelCallError, ModelConfigError, chatbot_model
from .rate_limiter import check_rate_limit_for_user
from .schema import (
    ChatRequest,
    ChatResponse,
    LoginRequest,
    RegisterRequest,
    TokenResponse,
    UsageResponse,
    UserResponse,
)


router = APIRouter()
logger = logging.getLogger(__name__)


def redis_client(request: Request) -> redis.Redis:
    return request.app.state.redis_client


def db_pool(request: Request):
    return request.app.state.db_pool


def history_key(user_id: str) -> str:
    return f"history:{user_id}"


def load_history(client: redis.Redis, user_id: str) -> list[str]:
    return client.lrange(history_key(user_id), 0, -1)


def save_history(client: redis.Redis, user_id: str, message: str, reply: str) -> int:
    key = history_key(user_id)
    pipe = client.pipeline()
    pipe.rpush(key, json.dumps({"role": "user", "content": message}, ensure_ascii=False))
    pipe.rpush(key, json.dumps({"role": "assistant", "content": reply}, ensure_ascii=False))
    pipe.ltrim(key, -settings.max_history_messages, -1)
    pipe.expire(key, 30 * 24 * 60 * 60)
    pipe.llen(key)
    *_, history_length = pipe.execute()
    return int(history_length)


@router.get("/", tags=["Info"])
def root():
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "endpoints": {
            "health": "GET /health",
            "ready": "GET /ready",
            "token": "POST /auth/token",
            "chat": "POST /chat",
            "usage": "GET /usage",
        },
    }


@router.get("/health", tags=["Health"])
def health(request: Request):
    return {
        "status": "ok",
        "uptime_seconds": round(time.time() - request.app.state.start_time, 1),
        "instance": request.app.state.instance_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/ready", tags=["Health"])
def ready(request: Request):
    if not request.app.state.is_ready or request.app.state.is_draining:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Not ready")
    if not chatbot_model.is_configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="OPENAI_API_KEY is not configured",
        )
    try:
        redis_client(request).ping()
    except redis.RedisError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Redis unavailable") from exc
    try:
        ping_db(db_pool(request))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="PostgreSQL unavailable") from exc
    return {
        "status": "ready",
        "redis": "ok",
        "postgres": "ok",
        "openai": "configured",
        "instance": request.app.state.instance_id,
    }


@router.post("/auth/register", response_model=UserResponse, tags=["Auth"])
def register(request: Request, body: RegisterRequest):
    try:
        user = create_user(db_pool(request), body.username, body.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return user


@router.post("/auth/token", response_model=TokenResponse, tags=["Auth"])
def login(request: Request, body: LoginRequest):
    user = authenticate_user(db_pool(request), body.username, body.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(user["username"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in_minutes": settings.jwt_expire_minutes,
    }


def run_chat(request: Request, user_id: str, message: str) -> ChatResponse:
    client = redis_client(request)
    rate_limit = check_rate_limit_for_user(user_id)
    check_budget_for_user(user_id)

    input_tokens = max(1, len(message.split()) * 2)
    history = load_history(client, user_id)
    try:
        reply = chatbot_model.generate(message, history)
    except ModelConfigError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        ) from exc
    except ModelCallError as exc:
        logger.warning(
            "openai_error",
            extra={"extra": {"event": "openai_error", "error": str(exc)[:500]}},
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="OpenAI API returned an error",
        ) from exc

    output_tokens = max(1, len(reply.split()) * 2)
    usage = record_usage(user_id, input_tokens, output_tokens)
    usage["requests_remaining"] = rate_limit["remaining"]
    history_length = save_history(client, user_id, message, reply)

    logger.info(
        "chatbot_call",
        extra={
            "extra": {
                "event": "chatbot_call",
                "user_id": user_id,
                "input_tokens": input_tokens,
                "output_tokens": output_tokens,
            }
        },
    )

    return ChatResponse(
        reply=reply,
        message=message,
        user_id=user_id,
        history_length=history_length,
        usage=usage,
        model=settings.openai_model,
        served_by=request.app.state.instance_id,
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@router.post("/chat", response_model=ChatResponse, tags=["Chat"])
def chat(
    request: Request,
    body: ChatRequest,
    user_id: str = Depends(verify_jwt),
):
    return run_chat(request, user_id, body.message)


@router.get("/usage", response_model=UsageResponse, tags=["Usage"])
def usage(user_id: str = Depends(verify_jwt)):
    spent = get_spend(user_id)
    return {
        "user_id": user_id,
        "spent_usd": round(spent, 6),
        "budget_usd": settings.monthly_budget_usd,
        "remaining_usd": round(settings.monthly_budget_usd - spent, 6),
    }
