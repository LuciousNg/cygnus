# Cygnus

**Autonomous CI/CD Repair Agent**

Cygnus is a CLI-first AI DevOps agent designed to investigate failed CI/CD runs, diagnose likely root causes, generate constrained code patches, validate them in an isolated workspace, and prepare Pull Requests for human review.

## Product principles

- Reliability before autonomy.
- Safe-by-default execution.
- Human review before repository changes are published.
- Provider independence across LLM vendors.
- Reproducible and observable repair runs.

## Intended workflow

1. Select a GitHub repository and failed workflow run.
2. Retrieve and sanitize relevant CI logs.
3. Diagnose the failure and return structured evidence.
4. Generate a constrained patch.
5. Validate patch syntax and path scope.
6. Run configured checks in a restricted, disposable sandbox.
7. Retry within explicit limits when validation fails.
8. Present a report and request approval.
9. Create a Pull Request after explicit user approval.

Cygnus does not automatically merge changes.

## Initial interface

The primary interface is a local CLI. GitHub Actions integration will be added after the core CLI and repair workflow are established.

## Planned technology

- Python 3.12+
- uv
- Typer and Rich
- LangGraph
- LiteLLM behind an internal provider interface
- Pydantic v2
- Git CLI
- Docker SDK
- httpx and GitHub REST API
- SQLite
- pytest, Ruff, and mypy

## Project status

**M0 Research & Architecture accepted. M1 awaits separate owner authorization.**

The repository currently contains project documentation and implementation scaffolding. Application behavior has not been implemented yet.

See `docs/` for requirements, architecture, security, module design, and roadmap.
