# Python service template

A starting point for Python services using FastAPI, Pydantic, and [uv](https://docs.astral.sh/uv/). It includes a working HTTP API and optional examples for PostgreSQL, gRPC, and OpenTelemetry. Use the examples as patterns to replace, not production-ready features.

## How it fits together

```text
HTTP  ──> FastAPI ──> greetings/controller ──> greetings/service
                  └─> notes/controller ──────> notes/service ──> Core repository ──> PostgreSQL

gRPC (optional) ────> gRPC adapter ──────────> greetings/service
```

Controllers translate requests; services own business logic; repositories own database queries. HTTP tracing is opt-in. The default HTTP service needs **no database or collector**; `/notes` returns 503 until a database is configured.

## New repository setup

Create a repository using [this template](https://github.com/vibed-coded/python-template), then clone it. You need Git, Make, curl, and [uv](https://docs.astral.sh/uv/getting-started/installation/); Docker is optional. If **Use this template** isn't available, see [bootstrap alternatives](docs/REFERENCE.md#bootstrap-alternatives). From your checkout:

```sh
uv python install 3.12
uv sync --locked
make check
make run
```

In another terminal:

```sh
curl -fsS http://127.0.0.1:8000/greetings/Ada  # {"greeting":"Hello, Ada!"}
curl -fsS http://127.0.0.1:8000/healthz       # {"status":"ok"}
```

Open [API docs](http://127.0.0.1:8000/docs). Stop the server with Ctrl-C. `make check` skips the PostgreSQL integration test unless `TEST_DATABASE_URL` is set; CI runs it against PostgreSQL.

## Try the database

With Docker Compose installed and port 8000 free:

```sh
docker compose run --rm --build app alembic upgrade head
docker compose up -d
curl -fsS --retry 5 --retry-all-errors http://127.0.0.1:8000/readyz
curl -fsS -H 'Content-Type: application/json' -d '{"text":"Hello, PostgreSQL"}' \
  http://127.0.0.1:8000/notes
# Use the returned ID in a GET to /notes/{id}.
docker compose down  # keeps data
```

Compose uses **local-only credentials**, binds HTTP to localhost, and keeps PostgreSQL data in a named volume. `docker compose down --volumes` deletes that data. The notes API has no authentication; replace or protect it before deployment. See [database setup, migrations, and testing](docs/REFERENCE.md#database).

## Find your way around

| Want to… | Start here |
| --- | --- |
| Change the sample HTTP feature | `src/app/domains/greetings/{controller,service}.py` |
| Add a domain | Add its guide, controller, and service under `src/app/domains/`; register its controller in `src/app/router.py` |
| Use SQLAlchemy Core, not an ORM | `src/app/domains/notes/repository.py` and `migrations/` |
| Run the optional gRPC example | [gRPC reference](docs/REFERENCE.md#grpc) |
| Enable tracing and find request logs | [Telemetry and logging](docs/REFERENCE.md#telemetry-and-logging) |
| Build or publish the image | [Containers and CI](docs/REFERENCE.md#containers-and-ci) |
| Run tests or profile a workload | `make check`, `make report`, and [profiling](docs/PROFILING.md) |

For architecture boundaries and the agent workflow, read [AGENTS.md](AGENTS.md) and the relevant domain's `AGENTS.md`. The [reference](docs/REFERENCE.md) covers configuration, commands, and operational caveats.

## Make it yours

1. Update the project metadata in `pyproject.toml`, the API title in `src/app/main.py`, and this README. Run `uv lock` after changing dependencies or metadata.
2. Replace `greetings` with your domain; update its router registration, tests, and profiling workload. Update or remove the gRPC adapter when replacing greetings.
3. Replace or remove `notes` and its migrations if you don't need persistence. Keep `core` and the health probes; add readiness dependencies appropriate to your service.
