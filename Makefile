.PHONY: check sync run lint test report profile

check: lint test

sync:
	uv sync

run:
	uv run app

lint:
	uv run ruff check .

test:
	uv run pytest

report:
	rm -f reports/junit.xml reports/coverage.xml
	uv run pytest --junitxml=reports/junit.xml --cov=app --cov-branch \
		--cov-report=term-missing --cov-report=xml:reports/coverage.xml

profile:
	mkdir -p reports
	uv run python -m profiling.greetings --iterations 10000 --output reports/greetings.pstats
