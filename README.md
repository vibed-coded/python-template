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
  and `tests/test_profiling.py` to exercise your new service. Update or remove
  the gRPC adapter if you replace greetings. Replace the optional `notes` domain
  and its migration with your own persistence example if needed. Keep `core` and
  the health probes.

Read [AGENTS.md](AGENTS.md) for architecture rules and the agent workflow.

## Run with Docker

```sh
docker build -t python-template .
docker run --rm -p 127.0.0.1:8000:8000 python-template
```

The image uses Python 3.12 slim and runs as a non-root user with only runtime
HTTP dependencies and the migration CLI. It starts without a database unless
`DATABASE_URL` is set.

### Run the app and PostgreSQL with Compose

From the repository root, using Docker Compose v2 or newer:

```sh
docker compose config --quiet
docker compose run --rm --build app alembic upgrade head  # starts the DB and applies migrations
docker compose up -d
curl -fsS http://127.0.0.1:8000/readyz
curl -fsS -H 'Content-Type: application/json' -d '{"text":"Hello, PostgreSQL"}' \
  http://127.0.0.1:8000/notes  # e.g. {"id":1,"text":"Hello, PostgreSQL"}
curl -fsS http://127.0.0.1:8000/notes/1  # use the ID returned by POST
```

Compose keeps PostgreSQL on its internal network, binds HTTP to localhost, and
stores data in a named volume. The credentials in `compose.yaml` are for local
development only. `docker compose down` stops the stack and keeps the data;
**`docker compose down --volumes` deletes the database.**

### Use the database example without Compose

Point `DATABASE_URL` at PostgreSQL using the `postgresql+psycopg://` scheme.
Supply deployment credentials via the environment, not a checked-in file.
Run `uv run --locked alembic upgrade head` before `make run`, and after pulling
changes with a new migration. When extending the example, update the Core table
in `src/app/domains/notes/repository.py`, run
`uv run alembic revision --autogenerate -m 'describe change'` against a database
that is at the current migration head, and review the generated migration.
The app never applies migrations on startup. The notes example is not an
authenticated API; keep it local or replace it before deploying.

To run the migration and read/write integration test against a **disposable**
PostgreSQL database, set `TEST_DATABASE_URL` to its `postgresql+psycopg://` URL
and run `make check`. Without that variable the integration test is skipped;
CI sets it and runs the test against a fresh PostgreSQL service.

### Pull the CI image from GHCR

Pull requests build the Dockerfile without registry credentials. After the
checks pass for a push to `main`, CI builds and publishes to
`ghcr.io/<owner>/<repo>` (lowercase). It publishes a full commit-SHA tag,
smoke-tests the image by digest, then updates the moving `main` tag. Use the
digest from the Actions run summary when you want to pin the exact image.

```sh
image=ghcr.io/your-owner/my-service:main
docker pull "$image"
docker run --rm -p 127.0.0.1:8000:8000 "$image"
```

Replace `your-owner` and `my-service` before running the commands. CI uses the
repository's `GITHUB_TOKEN`, not a personal token. On first publish, check the
package settings: GHCR packages are private by default. Make it public only if
intended, or authenticate Docker with a credential that has read access. If a
package already exists, grant this repository write access under **Manage Actions
access**; organization policy must also permit publishing packages.

## Health probes

Try either probe against the local app or the running container:

```sh
curl -fsS http://127.0.0.1:8000/healthz  # liveness:  {"status":"ok"}
curl -fsS http://127.0.0.1:8000/readyz   # readiness: {"status":"ready"}
```

Liveness tells an orchestrator whether the process is responding. Readiness
controls whether the service should receive traffic. With `DATABASE_URL` set,
`/readyz` checks PostgreSQL connectivity (not the migration version) and returns
503 when PostgreSQL is unavailable. With no database configured, readiness stays
200 and only the `/notes` endpoints return 503. Those endpoints also return 503
on database connection failures. `/healthz` is always independent of PostgreSQL.
Unexpected persistence failures return a generic 500.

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

## gRPC example

The optional gRPC process serves `template.greetings.v1.GreetingService/Greet`
from `src/app/rpc/v1/greetings.proto`. The gRPC adapter and the FastAPI controller
both delegate to the same greetings service. `make run` continues to serve HTTP;
in a second terminal, run:

```sh
uv run --locked --extra grpc app-grpc
```

With [grpcurl](https://github.com/fullstorydev/grpcurl) installed, call the server
with the checked-in contract (reflection is not enabled):

```sh
grpcurl -plaintext -import-path src -proto app/rpc/v1/greetings.proto \
  -d '{"name":"Ada"}' 127.0.0.1:50051 template.greetings.v1.GreetingService/Greet
# {"greeting":"Hello, Ada!"}
```

Change the listen address with `GRPC_BIND`. The default loopback listener uses
plaintext for local development only. Use TLS and suitable authentication before
exposing this transport remotely. After editing the contract, regenerate both
checked-in stubs with the locked compiler:

```sh
uv run --locked python -m grpc_tools.protoc -I src --python_out=src \
  --grpc_python_out=src src/app/rpc/v1/greetings.proto
```

## OpenTelemetry tracing

Tracing is off by default and makes no exporter connections. To see a trace
without running a collector, start the HTTP app with a console span exporter:

```sh
APP_TRACING_ENABLED=true OTEL_TRACES_EXPORTER=console make run
# In another terminal:
curl -fsS http://127.0.0.1:8000/greetings/Ada
```

Look for a `GET /greetings/{name}` span on stdout and matching `fields.trace_id`
and `fields.span_id` in the request and service logs on stderr. Spans are
batched, so allow a few seconds or stop the app gracefully to flush them. Incoming
W3C `traceparent` headers link the HTTP span to its upstream parent.

To export to an OpenTelemetry Collector listening on port 4318:

```sh
APP_TRACING_ENABLED=true OTEL_SERVICE_NAME=my-service \
  OTEL_EXPORTER_OTLP_PROTOCOL=http/protobuf \
  OTEL_EXPORTER_OTLP_ENDPOINT=http://127.0.0.1:4318 make run
```

`otlp` is the default exporter when tracing is enabled. This example supports
OTLP over `http/protobuf` only; a trace-specific endpoint set with
`OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` must include `/v1/traces`. HTTP tracing does
not capture bodies or arbitrary headers. Paths and query strings can appear in
spans; never put secrets in URLs. The gRPC process, metrics, and log export are
not instrumented by this example.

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
    greetings/         # greeting logic and HTTP controller
    notes/             # persistence example with a Core repository
    <domain>/          # each feature has AGENTS.md, controller.py, and service.py
  rpc/                 # opt-in gRPC adapter, contract, and generated stubs
  database.py          # PostgreSQL connection pool and readiness check
  telemetry.py         # opt-in tracing and OTLP exporter setup
migrations/            # Alembic revisions, applied explicitly
tests/
```

Controllers expose HTTP endpoints and call services. Services own business logic
and logging; the top-level router includes domain controllers, and `main.py`
adds that router to the app. Service exceptions are not caught by controllers,
so an error escaping a service remains an unhandled application exception.
