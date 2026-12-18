# python-template

Template for Python services: FastAPI, Pydantic, domain-driven layout, managed with [uv](https://docs.astral.sh/uv/).

## New repository setup

You need GitHub access, Git, Make, and curl. Use
[uv](https://docs.astral.sh/uv/getting-started/installation/) to install Python
3.12 (pinned in `.python-version`); no separate Python install or virtual
environment activation is needed. Docker is optional.

1. On [GitHub](https://github.com/vibed-coded/python-template), choose **Use this
   template → Create a new repository** and clone your new repository. Replace
   `YOUR-OWNER` and `my-service` with your GitHub owner and repository name.

   ```sh
   git clone https://github.com/YOUR-OWNER/my-service.git
   cd my-service
   ```

   If **Use this template** isn't available, create an empty GitHub repository
   and clone the source instead. This keeps the source history:

   ```sh
   git clone https://github.com/vibed-coded/python-template.git my-service
   cd my-service
   git remote set-url origin https://github.com/YOUR-OWNER/my-service.git
   git push -u origin main
   ```

2. If uv is missing, install it (macOS/Linux example, matching CI):

   ```sh
   curl -LsSf https://astral.sh/uv/0.11.7/install.sh | sh
   export PATH="$HOME/.local/bin:$PATH"
   ```

3. From the repository root, install the pinned Python and locked dependencies,
   check the project, and start the service:

   ```sh
   uv --version
   uv python install 3.12
   uv sync --locked
   make check
   make run
   ```

4. In a second terminal, verify the example endpoint and [health probes](#health-probes).
   Interactive API docs are at <http://127.0.0.1:8000/docs>. Stop the server with Ctrl-C.

   ```sh
   curl -fsS http://127.0.0.1:8000/greetings/Ada  # {"greeting":"Hello, Ada!"}
   ```

## Customize your service

- Update the README title and examples, GitHub repository description, Docker
  image tag in the examples, and the `title` in `src/app/main.py` (shown in API docs).
- Set your project description, authors, and version in `pyproject.toml`,
  then refresh `uv.lock` with `uv lock`. The distribution name (`app`), import
  package (`src/app`), and `app` command can all stay as-is; none needs to match
  your GitHub repository name. If you rename them, also update package discovery,
  imports, and command references in the Makefile and Dockerfile.
- Replace the example `greetings` domain and `tests/test_greetings.py` when you
  have a real feature. Swap the controller registration in `src/app/router.py`
  and add the new domain's `AGENTS.md`. Update the [example profiling workload](docs/PROFILING.md)
  and `tests/test_profiling.py` to exercise your new service. Keep `core` and the health probes.

Read [AGENTS.md](AGENTS.md) for architecture rules and the agent workflow.

## Run with Docker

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
make report           # JUnit XML + line/branch coverage in reports/
make profile          # CPU profile of the example workload in reports/
```

`make report` writes `reports/junit.xml` and `reports/coverage.xml` and prints
missing lines and branches. Reports are generated on demand so the regular test
run stays fast; no coverage threshold is enforced. CI uploads these files as the
`test-reports` artifact when they are available, including after test failures.

See [Local profiling](docs/PROFILING.md) for interpreting the CPU profile and
adapting the deterministic greetings workload to your own code. Profiling is
local and diagnostic, not a throughput benchmark or CI performance gate.

Pytest includes architecture checks for `AGENTS.md` guides, domain layout,
imports, and router registration.
The import checks examine static Python imports, not dynamic imports.

GitHub Actions runs lint and report generation and builds the Docker image on
pull requests and pushes to `main`. It does not start or publish the image.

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
    <domain>/          # each feature has AGENTS.md, controller.py, and service.py
tests/
```

Controllers expose HTTP endpoints and call services. Services own business logic
and logging; the top-level router includes domain controllers, and `main.py`
adds that router to the app. Service exceptions are not caught by controllers,
so an error escaping a service remains an unhandled application exception.
