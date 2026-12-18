"""HTTP controller for the greetings domain."""

from fastapi import APIRouter

from app.domains.greetings.service import Greeting, greet

router = APIRouter(prefix="/greetings", tags=["greetings"])


@router.get("/{name}")
async def get_greeting(name: str) -> Greeting:
    """Delegate greeting generation to the service."""
    return greet(name)
