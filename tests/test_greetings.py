from fastapi.testclient import TestClient

from app.main import create_app


def test_get_greeting() -> None:
    client = TestClient(create_app())
    response = client.get("/greetings/Ada")
    assert response.status_code == 200
    assert response.json() == {"greeting": "Hello, Ada!"}
