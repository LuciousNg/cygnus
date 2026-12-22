# Agent Instructions

## Project
Cygnus is an AI-powered CI/CD repair agent. It diagnoses failed CI runs, proposes code patches, validates them in an isolated environment, and prepares Pull Requests for human review.

## Before making changes
1. Read `README.md`.
2. Read relevant documents in `docs/`, especially `PRODUCT.md`, `REQUIREMENTS.md`, `ARCHITECTURE.md`, `MODULE_DESIGN.md`, and `SECURITY.md`.
3. Check `docs/ROADMAP.md` and identify the active milestone.
4. Inspect the existing repository before proposing or changing its structure.

## Operating rules
- Do not implement features outside the active milestone unless explicitly asked.
- Do not start coding when the task is research, planning, or architecture-only.
- Do not silently change an accepted architecture decision. Propose an ADR first.
- Prefer small, reviewable changes over large rewrites.
- Do not add dependencies without explaining why they are needed.
- Keep provider-specific SDKs behind the provider abstraction.
- Keep GitHub, Docker, filesystem, and LLM integrations outside core domain logic.
- Use typed interfaces and Pydantic validation at external boundaries.
- Never commit, push, or merge without explicit user authorization.
- Never expose secrets in logs, prompts, test fixtures, or error messages.
- Never run untrusted repository code outside the designated sandbox.
- Do not mount the host Docker socket into an execution sandbox.
- Do not assume Docker alone provides complete isolation.

## Quality requirements
- Add or update tests for behavior changes.
- Run relevant tests, linting, and type checks before declaring a task complete.
- Report commands run, results, known limitations, and files changed.
- Do not claim a check passed if it was not actually run.
- Avoid placeholder implementations presented as finished functionality.

## Documentation
- Update documentation when behavior, configuration, architecture, or CLI commands change.
- Keep documentation concise and consistent with the implementation.
- Use `docs/adr/` for significant architecture decisions.

## Current phase
M0 Research & Architecture is accepted. The owner explicitly authorized M1 Project Foundation.
Keep implementation within M1 until the owner authorizes the next milestone.
