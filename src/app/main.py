"""FastAPI application factory. Register bounded-context routers here."""

from fastapi import FastAPI

from app.domains.greetings.router import router as greetings_router


def create_app() -> FastAPI:
    app = FastAPI(title="app")
    app.include_router(greetings_router)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
