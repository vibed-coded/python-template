"""Top-level HTTP router. Add each domain's controller here."""

from fastapi import APIRouter, HTTPException, Request

from app.domains.greetings.controller import router as greetings_router
from app.domains.notes.controller import router as notes_router

router = APIRouter()

router.include_router(greetings_router)
router.include_router(notes_router)


@router.get("/healthz", tags=["health"])
async def health() -> dict[str, str]:
    """Liveness probe: report that the process is running."""
    return {"status": "ok"}


@router.get("/readyz", tags=["health"])
async def readiness(request: Request) -> dict[str, str]:
    """Readiness probe: report whether the app can accept traffic."""
    if (database := getattr(request.app.state, "database", None)) is not None:
        from app.database import database_ready

        if not await database_ready(database):
            raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ready"}
