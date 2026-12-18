import json

import pytest
from fastapi.testclient import TestClient

from app.domains.core.logger import JsonFormatter
from app.domains.greetings import controller
from app.main import create_app


def test_get_greeting(caplog: pytest.LogCaptureFixture) -> None:
    client = TestClient(create_app())
    with caplog.at_level("INFO", logger="app.domains.greetings.service"):
        response = client.get("/greetings/Ada")

    assert response.status_code == 200
    assert response.json() == {"greeting": "Hello, Ada!"}
    record = next(record for record in caplog.records if record.message == "Greeting generated")
    fields = json.loads(JsonFormatter().format(record))["fields"]
    assert fields == {
        "greeting": "Hello, Ada!",
        "request_id": response.headers["X-Request-ID"],
    }


def test_service_errors_propagate(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(_name: str) -> controller.Greeting:
        raise RuntimeError("service failed")

    monkeypatch.setattr(controller, "greet", fail)
    client = TestClient(create_app())

    with pytest.raises(RuntimeError, match="service failed"):
        client.get("/greetings/Ada")
