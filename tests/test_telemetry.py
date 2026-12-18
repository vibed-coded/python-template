from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from opentelemetry.trace import SpanKind

from app.main import create_app


def test_request_trace_and_log_correlation(
    caplog: pytest.LogCaptureFixture, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("OTEL_INSTRUMENTATION_HTTP_CAPTURE_HEADERS_SERVER_REQUEST", ".*")
    exporter = InMemorySpanExporter()
    provider = TracerProvider(shutdown_on_exit=False)
    provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace_id = "4bf92f3577b34da6a3ce929d0e0e4736"
    parent_id = "00f067aa0ba902b7"

    with (
        patch.object(exporter, "shutdown", wraps=exporter.shutdown) as shutdown,
        caplog.at_level("INFO"),
        TestClient(create_app(tracer_provider=provider)) as client,
    ):
        response = client.get(
            "/greetings/Ada",
            headers={"traceparent": f"00-{trace_id}-{parent_id}-01", "Authorization": "secret"},
        )
        (span,) = exporter.get_finished_spans()

    shutdown.assert_called_once()
    assert response.status_code == 200
    assert span.kind == SpanKind.SERVER
    assert span.context.trace_id == int(trace_id, 16)
    assert span.parent.span_id == int(parent_id, 16)
    assert span.attributes["http.route"] == "/greetings/{name}"
    assert not any(key.startswith("http.request.header.") for key in span.attributes)
    correlated = [
        record.structured_fields
        for record in caplog.records
        if record.message in {"Incoming request", "Greeting generated"}
    ]
    assert len(correlated) == 2
    for fields in correlated:
        assert fields["trace_id"] == trace_id
        assert fields["span_id"] == f"{span.context.span_id:016x}"
        assert fields["request_id"] == response.headers["X-Request-ID"]


def test_tracing_is_off_by_default() -> None:
    with (
        patch("app.telemetry.create_tracer_provider") as configure,
        TestClient(create_app()) as client,
    ):
        assert client.get("/greetings/Ada").status_code == 200
    configure.assert_not_called()
