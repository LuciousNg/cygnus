# ADR 0001: Use a Modular Monolith

- Status: Accepted
- Date: 2026-12-22

## Context
The initial product is a CLI application. Microservices would add deployment and operational complexity before there is evidence that independent services are needed.

## Decision
Use a modular monolith with explicit boundaries between core logic, application use cases, and external adapters.

## Consequences
Positive:
- Easier local development and testing.
- Clear module boundaries.
- Lower deployment complexity.
- Can extract services later if justified.

Trade-offs:
- Requires discipline to prevent cross-module coupling.
- A single process shares runtime and deployment lifecycle.
