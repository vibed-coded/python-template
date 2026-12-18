"""HTTP adapter for the notes use case."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, Request
from pydantic import BaseModel, Field

from app.domains.core.errors import NotFoundError
from app.domains.notes import service

router = APIRouter(prefix="/notes", tags=["notes"])


class NoteInput(BaseModel):
    text: str = Field(min_length=1, max_length=500)


def notes_repository(request: Request) -> service.NoteRepository:
    if (database := request.app.state.database) is None:
        raise HTTPException(status_code=503, detail="Notes persistence is not configured")
    from app.domains.notes.repository import PostgresNotes

    return PostgresNotes(database)


Repository = Annotated[service.NoteRepository, Depends(notes_repository)]


@router.post("", status_code=201)
async def create_note(payload: NoteInput, repository: Repository) -> service.Note:
    try:
        return await service.create_note(repository, payload.text)
    except service.NotesUnavailable as exc:
        raise HTTPException(status_code=503, detail="Notes store unavailable") from exc


@router.get("/{note_id}")
async def get_note(
    note_id: Annotated[int, Path(ge=1, le=2_147_483_647)], repository: Repository
) -> service.Note:
    try:
        return await service.get_note(repository, note_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except service.NotesUnavailable as exc:
        raise HTTPException(status_code=503, detail="Notes store unavailable") from exc
