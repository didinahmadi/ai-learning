"""FastAPI entry point. Run locally: `uv run uvicorn app.main:app --reload` (binds 127.0.0.1)."""

import ipaddress

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.config import Settings, get_settings
from app.routes import books, health


def _is_loopback(host: str | None) -> bool:
    if host is None:
        return False
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return host == "localhost"


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title="AI Learning Platform — Phase 1 RAG POC",
        description="Local-only PDF → chunks → embeddings → pgvector search. No auth yet.",
        version="0.1.0",
    )

    @app.middleware("http")
    async def local_only(request: Request, call_next):
        # Defense in depth on top of binding uvicorn to 127.0.0.1: there is no
        # authentication in Phase 1, so refuse any non-loopback client.
        if not settings.allow_remote_access and not _is_loopback(
            request.client.host if request.client else None
        ):
            return JSONResponse(
                status_code=403,
                content={"detail": "API is restricted to local development access"},
            )
        return await call_next(request)

    app.include_router(health.router)
    app.include_router(books.router)
    return app


app = create_app()
