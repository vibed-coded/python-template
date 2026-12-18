"""Top-level HTTP router. Add each domain's controller here."""

from fastapi import APIRouter

from app.domains.greetings.controller import router as greetings_router

router = APIRouter()

router.include_router(greetings_router)


@router.get("/healthz", tags=["health"])
async def health() -> dict[str, str]:
    """Liveness probe: report that the process is running."""
    return {"status": "ok"}


@router.get("/readyz", tags=["health"])
async def readiness() -> dict[str, str]:
    """Readiness probe: report whether the app can accept traffic."""
    return {"status": "ready"}
