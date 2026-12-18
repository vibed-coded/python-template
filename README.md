# python-template

Template for Python services: FastAPI, Pydantic, domain-driven layout, managed with [uv](https://docs.astral.sh/uv/).

## Run

```sh
make sync             # install dependencies with uv
make run              # http://localhost:8000, docs at /docs
```

Try the example domain: `curl http://localhost:8000/greetings/Ada` returns
`{"greeting":"Hello, Ada!"}`.

### Run with Docker

```sh
docker build -t python-template .
docker run --rm -p 127.0.0.1:8000:8000 python-template
```

The image uses Python 3.12 slim and runs as a non-root user with only runtime
dependencies.

## Health probes

Try either probe against the local app or the running container:

```sh
curl -fsS http://127.0.0.1:8000/healthz  # liveness:  {"status":"ok"}
curl -fsS http://127.0.0.1:8000/readyz   # readiness: {"status":"ready"}
```

Liveness tells an orchestrator whether the process is responding. Readiness
controls whether the service should receive traffic. This template has no
readiness dependencies, so `/readyz` returns HTTP 200 once the app is serving.
If you add a condition that makes the service temporarily unable to handle
traffic, return HTTP 503 from `/readyz` until it clears. Keep `/healthz`
independent of external dependencies.

## Check

```sh
make check            # lint and test (also the default target)
make lint             # Ruff only
make test             # pytest only
```

Pytest includes architecture checks for domain layout, imports, and router registration.
The import checks examine static Python imports, not dynamic imports.

GitHub Actions runs `make check` and builds the Docker image on pull requests
and pushes to `main`. It does not start or publish the image.

## Logging

Use the core logger with keyword fields. `make run` writes one JSON record per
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
  main.py              # app factory and top-level router registration
  router.py            # top-level router; add each domain controller here
  domains/
    core/              # Entity, ValueObject, domain errors, structured logging
    greetings/
      controller.py    # HTTP routes; delegates work to the service
      service.py       # greeting logic and logging
    <domain>/          # each domain follows controller.py + service.py
tests/
```

Controllers expose HTTP endpoints and call services. Services own business logic
and logging; the top-level router includes domain controllers, and `main.py`
adds that router to the app. Service exceptions are not caught by controllers,
so an error escaping a service remains an unhandled application exception.
