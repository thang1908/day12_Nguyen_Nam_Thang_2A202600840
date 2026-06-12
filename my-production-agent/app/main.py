from __future__ import annotations

import json
import logging
import signal
import socket
import time
from contextlib import asynccontextmanager
from datetime import datetime, timezone

import redis
import uvicorn
from fastapi import FastAPI, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .db import create_pool, init_db, seed_default_user
from .router import router


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra"):
            payload.update(record.extra)
        return json.dumps(payload, ensure_ascii=False)


handler = logging.StreamHandler()
handler.setFormatter(JsonFormatter())
logging.basicConfig(level=settings.log_level, handlers=[handler], force=True)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("startup", extra={"extra": {"event": "startup", "instance": app.state.instance_id}})
    app.state.redis_client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    app.state.redis_client.ping()
    app.state.db_pool = create_pool()
    init_db(app.state.db_pool)
    seed_default_user(app.state.db_pool)
    app.state.is_ready = True

    yield

    app.state.is_ready = False
    app.state.db_pool.close()
    app.state.redis_client.close()
    logger.info("shutdown", extra={"extra": {"event": "shutdown", "instance": app.state.instance_id}})


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    lifespan=lifespan,
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url=None,
)

app.state.start_time = time.time()
app.state.instance_id = socket.gethostname()
app.state.is_ready = False
app.state.is_draining = False
app.state.redis_client = None
app.state.db_pool = None

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

app.include_router(router)


@app.middleware("http")
async def request_middleware(request: Request, call_next):
    if request.app.state.is_draining and request.url.path not in {"/health", "/ready"}:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": "Server is shutting down"},
        )

    started = time.time()
    response: Response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Served-By"] = request.app.state.instance_id

    logger.info(
        "request",
        extra={
            "extra": {
                "event": "request",
                "method": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "duration_ms": round((time.time() - started) * 1000, 2),
            }
        },
    )
    return response


def shutdown_handler(signum, _frame):
    app.state.is_draining = True
    app.state.is_ready = False
    logger.info("signal", extra={"extra": {"event": "signal", "signum": signum}})


signal.signal(signal.SIGTERM, shutdown_handler)
signal.signal(signal.SIGINT, shutdown_handler)


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.environment == "development",
        timeout_graceful_shutdown=30,
    )
