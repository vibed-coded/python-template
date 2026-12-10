# python-template

Template for Python services: FastAPI, Pydantic, domain-driven layout, managed with [uv](https://docs.astral.sh/uv/).

## Run

```sh
uv sync
uv run app            # http://localhost:8000, docs at /docs
```

## Check

```sh
uv run ruff check .
uv run pytest
```

## Layout

```
src/app/
  main.py              # app factory, /health; register domain routers here
  domains/
    core/              # Entity, ValueObject, domain errors used by all domains
    <domain>/          # one package per bounded context, e.g. billing/
      domain/          # entities, value objects, repository protocols (no I/O)
      application/     # use cases / services
      infrastructure/  # repository adapters, external clients
      api/             # routers, request/response schemas, DI wiring
tests/
```

Dependencies point inward: `api` -> `application` -> `domain`. `infrastructure`
implements protocols declared in `domain`; the domain layer imports nothing
from the others.
