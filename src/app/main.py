"""FastAPI application factory."""

from fastapi import FastAPI

from app.middleware import RequestLoggingMiddleware
from app.router import router


def create_app() -> FastAPI:
    app = FastAPI(title="app")
    app.add_middleware(RequestLoggingMiddleware)
    app.include_router(router)
    return app
