# Contributing

## Current status

Cygnus is in M0 — Research & Architecture. The initial contribution priority is reviewing requirements, architecture, security boundaries, and milestone acceptance criteria.

## Development principles

- Read `AGENTS.md` and relevant documents under `docs/` before making changes.
- Keep changes scoped to the active milestone.
- Add tests for behavior changes.
- Run formatting, linting, type checks, and relevant tests.
- Never commit secrets, local databases, generated logs, or private repository data.
- Do not run untrusted code outside the designated sandbox.

## Proposing architecture changes

For a significant architecture decision, add an ADR under `docs/adr/` describing context, decision, alternatives, and consequences. Mark it Proposed until accepted by the project owner.
