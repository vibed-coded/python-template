import json
import sys
from uuid import UUID

import pytest

from app.domains.core.logger import JsonFormatter, get_logger

logger = get_logger(__name__)


def test_log_fields_and_callsite(caplog: pytest.LogCaptureFixture) -> None:
    job_id = UUID(int=1)
    with caplog.at_level("INFO", logger=__name__):
        line = sys._getframe().f_lineno + 1
        logger.info("Job %s started", 42, job_id=job_id, metadata={"attempt": 1})

    (record,) = caplog.records
    assert json.loads(JsonFormatter().format(record)) == {
        "level": "INFO",
        "message": "Job 42 started",
        "file": __file__,
        "function": "test_log_fields_and_callsite",
        "line": line,
        "fields": {"job_id": str(job_id), "metadata": {"attempt": 1}},
    }


@pytest.mark.parametrize("explicit_error", [True, False])
def test_log_exception(caplog: pytest.LogCaptureFixture, explicit_error: bool) -> None:
    try:
        raise ValueError("invalid value")
    except ValueError as exc:
        if explicit_error:
            logger.error("Job failed", error=exc, job_id=42)
        else:
            logger.exception("Job failed", job_id=42)

    (record,) = caplog.records
    entry = json.loads(JsonFormatter().format(record))
    assert entry["level"] == "ERROR"
    assert entry["fields"] == {"job_id": 42}
    assert entry["error"]["type"] == "ValueError"
    assert entry["error"]["message"] == "invalid value"
    assert "ValueError: invalid value" in entry["error"]["traceback"]
