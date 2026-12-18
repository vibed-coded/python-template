"""Top-level HTTP router. Add each domain's controller here."""

from fastapi import APIRouter

from app.domains.greetings.controller import router as greetings_router

router = APIRouter()

router.include_router(greetings_router)


@router.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
