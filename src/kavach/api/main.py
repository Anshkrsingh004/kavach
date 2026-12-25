"""FastAPI app factory.

    uv run uvicorn "kavach.api.main:create_app" --factory --reload

Mounts health + investigation routes, creates DB tables on startup, and applies
an in-process per-client rate limit (slowapi — no Redis). The Telegram webhook
route is added by ``kavach.bot.telegram`` (M3c).
"""

from __future__ import annotations

from fastapi import FastAPI
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.middleware import SlowAPIMiddleware
from slowapi.util import get_remote_address

from kavach.api.routes import health, investigate
from kavach.bot import telegram as telegram_bot
from kavach.config import get_settings
from kavach.persistence.db import get_engine, init_tables


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title="Kavach API", version="0.1.0")

    limiter = Limiter(key_func=get_remote_address, default_limits=[settings.rate_limit])
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)  # type: ignore[arg-type]
    app.add_middleware(SlowAPIMiddleware)

    init_tables(get_engine())

    app.include_router(health.router)
    app.include_router(investigate.router)
    app.include_router(telegram_bot.router)  # /telegram/webhook (503 until a token is set)
    return app
