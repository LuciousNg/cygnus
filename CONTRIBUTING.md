# Contributing

## Current status

The M0 design is accepted and M1 is active. Install from the lockfile and use the [quality commands](README.md#run-the-quality-checks). Update `uv.lock` with `uv lock` when dependencies change.

M1 uses PyYAML for bounded YAML input and its type stubs for mypy. The provider, workflow, HTTP and Docker libraries belong to the milestones that add those integrations.

## Development principles

- Read `AGENTS.md` and relevant documents under `docs/` before making changes.
- Keep changes scoped to the active milestone.
- Add tests for behavior changes.
- Run formatting, linting, type checks, and relevant tests.
- Never commit secrets, local databases, generated logs, or private repository data.
- Do not run untrusted code outside the designated sandbox.

## Proposing architecture changes

For a significant architecture decision, add an ADR under `docs/adr/` describing context, decision, alternatives, and consequences. Mark it Proposed until accepted by the project owner.
