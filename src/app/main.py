"""FastAPI application factory."""

from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from os import getenv
from typing import TYPE_CHECKING

from fastapi import FastAPI

from app.middleware import RequestLoggingMiddleware
from app.router import router

if TYPE_CHECKING:
    from opentelemetry.sdk.trace import TracerProvider


def create_app(*, tracer_provider: TracerProvider | None = None) -> FastAPI:
    if tracer_provider is None and getenv("APP_TRACING_ENABLED") == "true":
        from app.telemetry import create_tracer_provider

        tracer_provider = create_tracer_provider()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            if url := getenv("DATABASE_URL"):
                from app.database import open_database

                app.state.database = open_database(url)
            yield
        finally:
            try:
                if app.state.database is not None:
                    await app.state.database.dispose()
            finally:
                if tracer_provider is not None:
                    tracer_provider.shutdown()

    app = FastAPI(title="app", lifespan=lifespan)
    app.state.database = None
    app.add_middleware(RequestLoggingMiddleware)
    app.include_router(router)
    if tracer_provider is not None:
        from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

        FastAPIInstrumentor.instrument_app(
            app,
            tracer_provider=tracer_provider,
            exclude_spans=["receive", "send"],
            # An empty list falls back to environment-based header capture.
            http_capture_headers_server_request=["(?!)"],
            http_capture_headers_server_response=["(?!)"],
        )
    return app
