import asyncio
import json
from uuid import UUID

import pytest
from fastapi import BackgroundTasks
from httpx2 import ASGITransport, AsyncClient

from app.domains.core.logger import JsonFormatter, get_logger
from app.main import create_app

logger = get_logger(__name__)


def test_request_ids_follow_overlapping_requests(caplog: pytest.LogCaptureFixture) -> None:
    app = create_app()

    async def exercise() -> dict[str, str]:
        barrier = asyncio.Barrier(2)

        @app.get("/trace/{name}")
        async def trace(name: str, background_tasks: BackgroundTasks) -> None:
            await barrier.wait()
            logger.info("Handling request", name=name)
            background_tasks.add_task(logger.info, "Background task", name=name)

        async with (
            AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client,
            asyncio.timeout(5),
        ):

            async def fetch(name: str) -> str:
                response = await client.get(f"/trace/{name}")
                logger.info("Outside request", name=name)
                assert response.status_code == 200
                return response.headers["X-Request-ID"]

            first, second = await asyncio.gather(fetch("first"), fetch("second"))
        return {"first": first, "second": second}

    with caplog.at_level("INFO"):
        request_ids = asyncio.run(exercise())

    assert request_ids["first"] != request_ids["second"]
    assert all(UUID(request_id).version == 4 for request_id in request_ids.values())

    formatter = JsonFormatter()
    entries = [json.loads(formatter.format(record)) for record in caplog.records]
    incoming = {
        entry["fields"]["path"]: entry["fields"]
        for entry in entries
        if entry["message"] == "Incoming request"
    }
    fields = {
        (entry["message"], entry["fields"]["name"]): entry["fields"]
        for entry in entries
        if "name" in entry.get("fields", {})
    }
    for name, request_id in request_ids.items():
        path = f"/trace/{name}"
        assert incoming[path] == {
            "request_id": request_id,
            "method": "GET",
            "path": path,
        }
        assert fields["Handling request", name]["request_id"] == request_id
        assert fields["Background task", name]["request_id"] == request_id
        assert "request_id" not in fields["Outside request", name]
