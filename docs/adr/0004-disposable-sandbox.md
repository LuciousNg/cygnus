# ADR 0004: Use disposable restricted workspaces for validation

- Status: Proposed
- Date: 2026-12-22

## Context
Validation commands execute repository-controlled code and may be malicious or destructive. The user's working tree must remain untouched.

## Decision
Apply patches to a disposable workspace or temporary worktree and run checks in a restricted, short-lived Docker container. The sandbox must not receive host credentials or the Docker socket. Network is disabled by default, with explicit opt-in for documented needs.

## Consequences
Positive:
- Better separation from the user's working tree.
- Easier cleanup and repeatability.
- Clear place to enforce resource limits.

Trade-offs:
- Some projects require network access or special build dependencies.
- Docker is not a complete security boundary; host-level isolation may be needed for stronger threat models.
