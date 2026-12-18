# Service template reference

Start with the [quick start](../README.md).

## Bootstrap alternatives

If **Use this template** isn't available, create an empty GitHub repository
and clone the source instead. This keeps the source history:

```sh
git clone https://github.com/vibed-coded/python-template.git my-service
cd my-service
git remote set-url origin https://github.com/YOUR-OWNER/my-service.git
git push -u origin main
```

If uv is missing, install it (macOS/Linux example, matching CI):

```sh
curl -LsSf https://astral.sh/uv/0.11.7/install.sh | sh
export PATH="$HOME/.local/bin:$PATH"
```

## Database

For a local PostgreSQL instance managed by Compose, see [Try the database](../README.md#try-the-database).

### Use an existing PostgreSQL instance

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

### Health probes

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

## Containers and CI

### Build and run locally

```sh
docker build -t python-template .
docker run --rm -p 127.0.0.1:8000:8000 python-template
```

The image uses Python 3.12 slim and runs as a non-root user with only runtime
HTTP dependencies and the migration CLI. It starts without a database unless
`DATABASE_URL` is set.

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

## gRPC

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

## Telemetry and logging

### Tracing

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

### Structured logs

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

## Checks and reports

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

See [Local profiling](PROFILING.md) for interpreting the CPU profile and
adapting the deterministic greetings workload to your own code. Profiling is
local and diagnostic, not a throughput benchmark or CI performance gate.

Pytest includes architecture checks for `AGENTS.md` guides, domain layout,
imports, and router registration.
The import checks examine static Python imports, not dynamic imports.
