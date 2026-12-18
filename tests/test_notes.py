import asyncio
import socket
from os import getenv
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient

from app.domains.core.errors import NotFoundError
from app.domains.notes import service
from app.main import create_app


class MemoryNotes:
    def __init__(self) -> None:
        self.notes: dict[int, service.Note] = {}

    async def add(self, text: str) -> service.Note:
        note = service.Note(len(self.notes) + 1, text)
        self.notes[note.id] = note
        return note

    async def find(self, note_id: int) -> service.Note | None:
        return self.notes.get(note_id)


def test_notes_service() -> None:
    repository = MemoryNotes()

    async def exercise() -> None:
        with pytest.raises(NotFoundError):
            await service.get_note(repository, 1)
        created = await service.create_note(repository, "Example")
        assert created == service.Note(1, "Example")
        assert await service.get_note(repository, 1) == created

    asyncio.run(exercise())


def test_notes_without_database(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    with TestClient(create_app()) as client:
        assert client.get("/notes/1").status_code == 503
        assert client.get("/readyz").status_code == 200


def test_database_outage_preserves_liveness_and_greetings(monkeypatch: pytest.MonkeyPatch) -> None:
    # Reserve a port without listening; no PostgreSQL server can be reached on it.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
        monkeypatch.setenv("DATABASE_URL", f"postgresql+psycopg://127.0.0.1:{port}/app")
        with TestClient(create_app()) as client:
            assert client.get("/healthz").status_code == 200
            assert client.get("/readyz").status_code == 503
            assert client.get("/notes/1").status_code == 503
            assert client.post("/notes", json={"text": "Example"}).status_code == 503
            assert client.get("/greetings/Ada").status_code == 200


def test_notes_postgres(monkeypatch: pytest.MonkeyPatch) -> None:
    if not (url := getenv("TEST_DATABASE_URL")):
        pytest.skip("set TEST_DATABASE_URL to a disposable PostgreSQL database")
    monkeypatch.setenv("DATABASE_URL", url)
    command.upgrade(Config(str(Path(__file__).resolve().parents[1] / "alembic.ini")), "head")

    with TestClient(create_app()) as client:
        assert client.get("/readyz").status_code == 200
        response = client.post("/notes", json={"text": "Stored in PostgreSQL"})
        assert response.status_code == 201
        note = response.json()
        assert note["text"] == "Stored in PostgreSQL"

    with TestClient(create_app()) as client:
        assert client.get(f"/notes/{note['id']}").json() == note
        assert client.get("/notes/2147483647").status_code == 404
