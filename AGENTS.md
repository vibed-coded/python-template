# Agent guide

## Architecture

- `src/app/main.py` creates the FastAPI app, configures middleware, and mounts the top-level router in `src/app/router.py`.
- Register each domain controller with the top-level router. Put HTTP routes and response mapping in `controller.py`; put business logic and domain logging in `service.py`. Services do not depend on FastAPI or controllers.
- Keep domains independent. Use `src/app/domains/core/` for shared primitives, not domain-specific behavior.
- Handle expected failures explicitly. Let unexpected service exceptions propagate past controllers so the request fails with a generic 500. Reserve process shutdown for conditions that make it unsafe to keep serving requests.
- Read the relevant domain's `AGENTS.md` before editing. New domains need a short `AGENTS.md` that explains what they own and what belongs elsewhere.

## Standards

- When asked to commit, use [Conventional Commits](https://www.conventionalcommits.org/), e.g. `feat(greetings): add greeting endpoint`.
- Follow [Twelve-Factor](https://12factor.net/) where applicable: keep deployment-specific configuration in environment variables, keep secrets out of the repo, and write logs to standard streams.

## Agent workflow

1. Read the issue and its acceptance criteria (`gh issue view <number>`). Check `git status --short`, preserve unrelated changes, and edit only what the issue needs.
2. Use the [README bootstrap](README.md#new-repository-setup) for a fresh checkout. Add or update focused tests for behavior changes, then run `make check`. For HTTP changes, also start the service with `make run` and exercise the affected endpoint.
3. Link the issue in the handoff or PR (`Closes #<number>` if the PR resolves it). Summarize what changed, which checks passed or were not run, and any blockers. Leave unrelated fixes out of the patch; link an existing follow-up issue or, if authorized, file one with the impact and a suggested next step.
