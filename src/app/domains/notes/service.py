"""Notes use cases, independent of HTTP and SQLAlchemy."""

from dataclasses import dataclass
from typing import Protocol

from app.domains.core.errors import NotFoundError
from app.domains.core.logger import get_logger

logger = get_logger(__name__)


@dataclass(frozen=True, slots=True)
class Note:
    id: int
    text: str


class NotesUnavailable(Exception):
    """The notes store could not complete an operation."""


class NoteRepository(Protocol):
    async def add(self, text: str) -> Note: ...
    async def find(self, note_id: int) -> Note | None: ...


async def create_note(repository: NoteRepository, text: str) -> Note:
    note = await repository.add(text)
    logger.info("Note created", note_id=note.id)
    return note


async def get_note(repository: NoteRepository, note_id: int) -> Note:
    note = await repository.find(note_id)
    if note is None:
        raise NotFoundError("Note not found")
    return note
