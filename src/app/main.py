"""FastAPI application factory. Register bounded-context routers here."""

from fastapi import FastAPI

from app.domains.greetings.router import router as greetings_router
from app.middleware import RequestLoggingMiddleware


def create_app() -> FastAPI:
    app = FastAPI(title="app")
    app.add_middleware(RequestLoggingMiddleware)
    app.include_router(greetings_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
