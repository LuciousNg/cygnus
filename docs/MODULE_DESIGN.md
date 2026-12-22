# Module Design

## Proposed source layout

```text
src/cygnus/
  cli/
    commands/
  application/
    use_cases/
    services/
  core/
    agent/
      nodes/
    diagnosis/
    patch/
    validation/
    policies/
  providers/
    adapters/
  integrations/
    github/
    git/
    docker/
  sandbox/
  storage/
  config/
  observability/
  security/
```

## Module responsibilities

- `cli`: command parsing, input validation, terminal output, and exit codes. No business logic.
- `application`: coordinates use cases such as starting a repair run, inspecting a run, approving PR creation, and validating configuration.
- `core/agent`: workflow state, graph construction, node contracts, and state transitions.
- `core/diagnosis`: diagnosis schemas, evidence representation, and quality checks.
- `core/patch`: patch metadata, validation rules, allowed paths, and lifecycle.
- `core/validation`: validation plans, results, retry decisions, and success criteria.
- `providers`: internal LLM interface, routing, adapters, and normalized provider errors.
- `integrations/github`: authentication, workflow-run metadata, logs, branches, and Pull Requests.
- `integrations/git`: repository inspection, temporary worktrees, diff operations, patch checks, and scoped commits.
- `integrations/docker` and `sandbox`: container lifecycle, workspace preparation, resource limits, command execution, output collection, and cleanup.
- `storage`: SQLite repositories for run metadata, state transitions, and safe artifact references.
- `config`: Pydantic configuration models, loading, defaults, and validation.
- `observability`: structured logging, run identifiers, event recording, and usage metadata.
- `security`: secret redaction, policy checks, path validation, credential handling, and permission boundaries.

## Dependency rules

- `core` must not depend on CLI, provider SDKs, GitHub SDKs, or Docker SDKs.
- `application` may depend on core contracts and injected adapter interfaces.
- `integrations` implement interfaces; they must not own business policy.
- `cli` calls application use cases.
- Cross-module communication should use explicit typed contracts.
- Avoid circular imports.
