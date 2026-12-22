# Architecture

## Architectural style

Use a modular monolith with explicit boundaries. A single Python application is sufficient for the initial product. Avoid microservices until a measured need exists.

## High-level layers

1. CLI: parses commands and presents results.
2. Application: coordinates use cases and dependencies.
3. Core: workflow state, diagnosis, patch policy, and validation decisions.
4. Adapters: LLM providers, GitHub, Git, Docker, and storage.
5. Infrastructure: configuration, logging, and runtime support.

## Workflow

1. Start a run from the CLI.
2. Resolve and validate repository and workflow-run identity.
3. Fetch CI metadata and logs.
4. Sanitize logs and remove likely secrets.
5. Diagnose failure using the selected LLM provider.
6. Validate structured diagnosis.
7. Generate a unified diff.
8. Validate patch paths and scope.
9. Apply patch in a disposable workspace.
10. Execute configured validation commands in a restricted sandbox.
11. If validation fails and retry budget remains, feed bounded failure evidence into another diagnosis/patch cycle.
12. Produce a run report.
13. With explicit user approval, prepare a branch and create a Pull Request.

## Workflow state

The state should include, at minimum:
- run_id
- repository identity
- workflow_run_id
- base_commit_sha
- sanitized log reference or bounded log content
- diagnosis
- patch metadata
- validation attempts
- retry count and limit
- current workflow status
- final report metadata

Avoid placing API keys, access tokens, or raw secrets in workflow state.

## Important boundaries

- Core workflow code must not import provider-specific SDKs.
- Core diagnosis and patch policy must not depend on GitHub API response objects.
- Sandbox execution must be behind an interface.
- Git operations must be explicit and scoped to a temporary worktree or workspace.
- Persistent storage must not become the source of truth for secrets.

## Failure handling

Represent failures with typed categories, such as:
- authentication
- repository_not_found
- workflow_run_not_found
- log_fetch
- provider_timeout
- provider_rate_limit
- invalid_model_output
- patch_rejected
- sandbox_start
- validation_failed
- github_write
- approval_required

Retry only transient failures. Do not retry policy violations as if they were transient errors.

## State persistence

Persist run metadata and state transitions in SQLite. Define which data is safe to persist and apply retention limits. Do not persist secrets or unredacted logs by default.
