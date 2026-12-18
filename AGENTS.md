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
3. For completed code or documentation changes, commit them on a branch, push it, and open a PR without waiting for a separate request. Do not merge the PR unless asked. If permissions or another blocker prevent this, report it. Preserve unrelated changes.
4. Link the issue in the handoff or PR (`Closes #<number>` if the PR resolves it). Summarize what changed, which checks passed or were not run, and any blockers. Leave unrelated fixes out of the patch; link an existing follow-up issue or, if authorized, file one with the impact and a suggested next step.

## Completion rubric

Apply the relevant rows to each task. Do not weaken a row's evidence to make work appear complete; explain missing evidence and remaining risk in the handoff.

| Area | Ready to hand off | Not ready |
| --- | --- | --- |
| Scope | Acceptance criteria are met; unrelated changes are preserved. | Behavior is incomplete, or unrelated changes are included without explanation. |
| Architecture | Domain guides and import boundaries are followed, or a deviation is explicitly justified. | HTTP, business logic, or domain ownership is mixed contrary to the guides. |
| Correctness | Focused tests cover changed behavior; relevant failures are resolved or clearly reported. | Changed behavior is untested, or tests were weakened to make the change pass. |
| Verification | `make check` passes; changed HTTP endpoints are exercised. Unrun checks are named with a reason. | Failures or skipped verification are hidden, or the handoff claims unrun checks passed. |
| Performance | Changes that may materially affect CPU, memory, I/O, or latency include a representative baseline/patch comparison and report the workload, metric, results, and tradeoffs. | Performance-sensitive changes have unexamined costs, or a single profile timing is presented as proof of improvement. |
| Operations | Configuration, logs, failure behavior, and artifacts are documented where relevant; secrets stay out of the repository and reports. | Environment assumptions are hidden, or logs/artifacts expose sensitive data. |
| Handoff | The issue is linked; changes, evidence, tradeoffs, and remaining risks are concise and reproducible. | The reviewer must rediscover what changed or which checks actually ran. |

For performance-sensitive work, compare the base revision and patch using the same inputs and environment. Use repeated **unprofiled** measurements for timing; use [profiling](docs/PROFILING.md) to identify CPU hot spots and call counts, not to prove latency improvements. Choose metrics and tools appropriate to the change; the example profile excludes HTTP and log output. If a representative comparison is not feasible, explain why and report the unmeasured risk.
