# python-template

Template for Python services: FastAPI, Pydantic, domain-driven layout, managed with [uv](https://docs.astral.sh/uv/).

## Run

```sh
uv sync
uv run app            # http://localhost:8000, docs at /docs
```

Try the example domain: `curl http://localhost:8000/greetings/Ada` returns
`{"greeting":"Hello, Ada!"}`.

## Check

```sh
uv run ruff check .
uv run pytest
```

## Logging

Use the core logger with keyword fields. `uv run app` writes one JSON record per
line to stderr at `INFO` and above, including the caller's file, function, and
line number.

```python
from app.domains.core.logger import get_logger

logger = get_logger(__name__)
logger.info("Job started", job_id=42, tags=["batch", "daily"])

try:
    int("invalid")
except ValueError as exc:
    logger.error("Invalid job ID", error=exc, job_id="invalid")
```

Keyword fields appear under `fields`. An exception passed as `error` (or captured
with `logger.exception(...)`) appears under `error` with its type, message, and
traceback when available.

The root app assigns each request a UUID and logs its method and path. Every log
written with `get_logger()` while handling that request automatically includes
`fields.request_id`. Routers and services don't need to pass the ID around. Use
the `X-Request-ID` response header to find the matching logs.

## Layout

```
src/app/
  main.py              # app factory, /health; register domain routers here
  domains/
    core/              # Entity, ValueObject, domain errors, structured logging
    greetings/         # example domain: service.py and router.py
    <domain>/          # split larger domains into layers as needed
      domain/          # entities, value objects, repository protocols (no I/O)
      application/     # use cases / services
      infrastructure/  # repository adapters, external clients
      api/             # routers, request/response schemas, DI wiring
tests/
```

Dependencies point inward: `api` -> `application` -> `domain`. `infrastructure`
implements protocols declared in `domain`; the domain layer imports nothing
from the others.
