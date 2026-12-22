# Technology Stack

## Proposed stack

| Area | Choice | Reason |
|---|---|---|
| Runtime | Python 3.12+ | Mature AI and automation ecosystem |
| Package management | uv | Reproducible and fast dependency management |
| CLI | Typer | Typed command definitions and maintainable CLI |
| Terminal output | Rich | Tables, progress, and readable diagnostics |
| Agent workflow | LangGraph | Explicit state transitions and bounded retry loops |
| LLM gateway | LiteLLM behind an internal interface | Multi-provider integration |
| Schemas | Pydantic v2 | Validate configuration and external/model output |
| Git | Git CLI | Mature diff, worktree, and patch operations |
| GitHub | httpx + GitHub REST API | Explicit API boundary and control |
| Sandbox | Docker SDK | Disposable container lifecycle |
| Local persistence | SQLite | Simple local run history |
| Logging | structlog | Structured, machine-readable events |
| Tests | pytest | Unit, integration, and end-to-end testing |
| Lint/format | Ruff | Fast Python linting and formatting |
| Type checking | mypy | Static type checking |

## Provider strategy

Initial providers:
- Anthropic
- OpenAI
- Google Gemini

All providers must implement the same internal interface. LiteLLM is an implementation detail behind that interface, not the public contract of the core agent.

The interface should normalize:
- message input and output
- structured output
- timeout behavior
- retryable and non-retryable errors
- token/usage metadata
- provider/model identifiers

Do not hard-code model names into workflow nodes. Model IDs belong in configuration.

## Version policy

Use compatible version ranges in project metadata and commit a lockfile. Pin exact versions through the lockfile for reproducible environments. Re-evaluate dependency versions during implementation rather than assuming this document is a permanent version pin.

## Alternatives to revisit

- Direct vendor SDK adapters instead of LiteLLM if provider-specific capabilities become important.
- A different workflow engine if LangGraph adds unnecessary complexity.
- PostgreSQL only if multi-user or server-side deployment becomes a real requirement.
