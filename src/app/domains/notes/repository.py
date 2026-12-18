"""SQLAlchemy Core adapter; no ORM models or sessions."""

from sqlalchemy import Column, Identity, Integer, MetaData, String, Table, insert, select
from sqlalchemy.exc import OperationalError, TimeoutError
from sqlalchemy.ext.asyncio import AsyncEngine

from app.domains.notes.service import Note, NotesUnavailable

notes = Table(
    "notes",
    MetaData(),
    Column("id", Integer, Identity(), primary_key=True),
    Column("text", String(500), nullable=False),
)


class PostgresNotes:
    def __init__(self, engine: AsyncEngine) -> None:
        self.engine = engine

    async def add(self, text: str) -> Note:
        stmt = insert(notes).values(text=text).returning(notes.c.id, notes.c.text)
        try:
            async with self.engine.begin() as connection:
                row = (await connection.execute(stmt)).one()
        except (OperationalError, TimeoutError) as exc:
            raise NotesUnavailable from exc
        return Note(row.id, row.text)

    async def find(self, note_id: int) -> Note | None:
        stmt = select(notes.c.id, notes.c.text).where(notes.c.id == note_id)
        try:
            async with self.engine.connect() as connection:
                row = (await connection.execute(stmt)).one_or_none()
        except (OperationalError, TimeoutError) as exc:
            raise NotesUnavailable from exc
        return None if row is None else Note(row.id, row.text)
