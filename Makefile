.PHONY: check sync run lint test

check: lint test

sync:
	uv sync

run:
	uv run app

lint:
	uv run ruff check .

test:
	uv run pytest
