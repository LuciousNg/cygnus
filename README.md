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

M1 provides an installed CLI that checks local configuration. It reads the selected YAML file and checks its structure, types and provider settings. Live provider calls, GitHub integration and repair execution are planned for later milestones.

## Install and check configuration

Use Python 3.12 or later and [uv](https://docs.astral.sh/uv/getting-started/installation/). Run these commands from the repository root to install from the lockfile and check the example configuration.

```sh
uv sync --locked
uv run --no-sync cygnus --help
uv run --no-sync cygnus config validate --config .cygnus.example.yml
```

Copy `.cygnus.example.yml` to `.cygnus.yml` to use the default path, or pass another path with `--config` (`-c`). Keep credentials out of YAML. The validator needs no API keys. Model identifiers are checked for syntax. Provider/model compatibility is qualified in M2.

The provider defaults are a 30-second request timeout, three total calls including retries and fallback, and a 1,024-token output limit. Choose `anthropic`, `openai`, or `gemini` and set its model identifier. Fallback is disabled by default. To enable it, set `llm.fallback.enabled` to true and supply its provider and model. M1 validates these settings without dispatching requests.

`config validate` exits with code 0 for valid input and code 2 for a configuration error. It prints a fixed error code and a next step on failure. The start and finish events on stderr are JSON lines with the same run ID. A failed check also prints the human-readable error on stderr. Events omit file paths, configuration values and environment contents.

## Run the quality checks

```sh
uv sync --locked --extra dev
uv run --no-sync ruff check .
uv run --no-sync mypy src tests
uv run --no-sync pytest
```

The tests exercise the installed CLI, YAML validation, log safety and the provider contract with a fake provider.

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

**M1 — Project Foundation.** M0 is accepted and the owner has authorized M1. See the [roadmap](docs/ROADMAP.md) for milestone exit evidence.

See `docs/` for requirements, architecture, security, module design, and roadmap.
