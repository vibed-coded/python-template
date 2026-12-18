import pytest


@pytest.fixture(autouse=True)
def isolate_app_config(monkeypatch: pytest.MonkeyPatch) -> None:
    """Tests should not contact a developer's database or trace collector by default."""
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("APP_TRACING_ENABLED", raising=False)
