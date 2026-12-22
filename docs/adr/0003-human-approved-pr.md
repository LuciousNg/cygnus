# ADR 0003: Require human approval before Pull Request creation

- Status: Proposed
- Date: 2026-12-22

## Context
Model-generated changes can be incorrect even when tests pass. The product should not silently publish or merge changes.

## Decision
Cygnus may diagnose, generate, and validate patches automatically. Creating a Pull Request requires explicit user approval. Automatic merge is out of scope.

## Consequences
Positive:
- Clear human control over repository writes.
- Lower risk from incorrect repairs.
- PR provides a reviewable artifact and audit trail.

Trade-offs:
- One manual step remains in the workflow.
- CLI approval UX and interrupted-run recovery must be designed.
