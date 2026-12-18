"""Structured logging built on Python's standard logging module."""

import json
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar

from opentelemetry.trace import get_current_span

_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)


@contextmanager
def request_log_context(request_id: str) -> Iterator[None]:
    """Attach a request ID to logs for the duration of the current request."""
    token = _request_id.set(request_id)
    try:
        yield
    finally:
        _request_id.reset(token)


class StructuredLogger(logging.LoggerAdapter):
    def process(self, msg: object, kwargs: dict[str, object]) -> tuple[object, dict[str, object]]:
        options = {
            key: kwargs.pop(key)
            for key in ("exc_info", "stack_info", "stacklevel")
            if key in kwargs
        }
        if isinstance(kwargs.get("error"), BaseException):
            options["exc_info"] = kwargs.pop("error")
        if (request_id := _request_id.get()) is not None:
            kwargs["request_id"] = request_id
        span_context = get_current_span().get_span_context()
        if span_context.is_valid:
            kwargs["trace_id"] = f"{span_context.trace_id:032x}"
            kwargs["span_id"] = f"{span_context.span_id:016x}"
        options["extra"] = {"structured_fields": kwargs}
        return msg, options


def get_logger(name: str) -> StructuredLogger:
    """Get a named logger that accepts structured keyword fields."""
    return StructuredLogger(logging.getLogger(name))


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        entry: dict[str, object] = {
            "level": record.levelname,
            "message": record.getMessage(),
            "file": record.pathname,
            "function": record.funcName,
            "line": record.lineno,
        }
        fields = getattr(record, "structured_fields", {})
        if fields:
            entry["fields"] = fields
        if record.stack_info:
            entry["stack"] = record.stack_info
        if record.exc_info and (error := record.exc_info[1]) is not None:
            details = {"type": type(error).__name__, "message": str(error)}
            if record.exc_info[2] is not None:
                details["traceback"] = self.formatException(record.exc_info)
            entry["error"] = details

        try:
            return json.dumps(entry, default=str, allow_nan=False)
        except (TypeError, ValueError):
            # Non-finite numbers, circular containers, or unsupported dict keys.
            entry["fields"] = {key: repr(value) for key, value in fields.items()}
            return json.dumps(entry)
