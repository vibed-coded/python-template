"""FastAPI application factory. Register bounded-context routers here."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    app = FastAPI(title="app")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app
