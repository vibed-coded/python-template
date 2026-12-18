# Agent guide

## Architecture

- `src/app/main.py` creates the FastAPI app, configures middleware, and mounts the top-level router in `src/app/router.py`.
- Register each domain controller with the top-level router. Put HTTP routes and response mapping in `controller.py`; put business logic and domain logging in `service.py`. Services do not depend on FastAPI or controllers.
- Keep domains independent. Use `src/app/domains/core/` for shared primitives, not domain-specific behavior.
- Handle expected failures explicitly. Let unexpected service exceptions propagate past controllers so the request fails with a generic 500. Reserve process shutdown for conditions that make it unsafe to keep serving requests.
- Read a domain's `AGENT.md` before changing it. When adding a domain, write a short `AGENT.md` that explains what the domain owns and what belongs elsewhere.

## Standards

- When asked to commit, use [Conventional Commits](https://www.conventionalcommits.org/), e.g. `feat(greetings): add greeting endpoint`.
- Follow [Twelve-Factor](https://12factor.net/) where applicable: keep deployment-specific configuration in environment variables, keep secrets out of the repo, and write logs to standard streams.

## Scope of work

Use `make sync` to install dependencies and `make run` to start the app. Finish the requested task and run `make check` (or `make lint` / `make test` individually). You don't need to fix every unrelated problem you find. For actionable work outside the current scope, check for an existing issue with `gh issue list`; if none exists, use `gh issue create` to record the problem, why it matters, and a suggested next step. Share the issue link in your handoff.
