"""Opt-in tracing configuration; the app owns its provider and exporter."""

from os import getenv

from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter


def create_tracer_provider() -> TracerProvider:
    exporter_name = getenv("OTEL_TRACES_EXPORTER", "otlp")
    if exporter_name == "console":
        exporter = ConsoleSpanExporter()
    elif exporter_name == "otlp":
        protocol = getenv("OTEL_EXPORTER_OTLP_TRACES_PROTOCOL") or getenv(
            "OTEL_EXPORTER_OTLP_PROTOCOL", "http/protobuf"
        )
        if protocol != "http/protobuf":
            raise ValueError("This template supports only OTLP http/protobuf")
        exporter = OTLPSpanExporter()
    else:
        raise ValueError("OTEL_TRACES_EXPORTER must be 'otlp' or 'console'")

    provider = TracerProvider(
        resource=Resource.create({"service.name": getenv("OTEL_SERVICE_NAME", "python-template")}),
        shutdown_on_exit=False,
    )
    provider.add_span_processor(BatchSpanProcessor(exporter))
    return provider
