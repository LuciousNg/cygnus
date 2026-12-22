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

## Proposed application contracts

| Boundary | Inputs and outputs | Ownership |
|---|---|---|
| CI reader | Repository selector and run ID → verified run identity and bounded job-log stream | GitHub adapter owns HTTP, credentials and response normalization. Log handling owns redaction and excerpts. See [GitHub integration](GITHUB_INTEGRATION.md). |
| LLM provider | Provider-neutral request → validated structured value and usage, or typed error | Provider adapter owns vendor translation. Core owns diagnosis and patch policy. |
| Patch workspace | Immutable base and checked diff → disposable workspace and applied change manifest | Git adapter owns Git operations. Core owns scope decisions. |
| Sandbox runner | Disposable workspace reference, locally authorized command arguments and limits → command outcomes, bounded output and cleanup status | Sandbox owns lifecycle. Docker adapter owns runtime translation. |
| Run store | Run state, transition and artifact metadata → durable record or typed storage error | SQLite adapter owns transactions. Application owns state transitions. |
| PR publisher | Validated candidate identity, approved target and publication record → PR identity or typed failure | Application owns approval and reconciliation decisions. Git and GitHub adapters own external writes. |

### LLM provider

The M1 interface defines the contract and validates provider configuration. M2 adds routing, concrete calls and normalized responses for supported provider/model pairs.

| Type | Required data |
|---|---|
| Request | Provider and model from validated config, run ID, bounded messages with roles, response schema, deadline and output limit. No credentials or raw CI logs. |
| Success | Schema-validated value, actual provider and model, latency, and input/output usage when reported. Missing usage is unknown. |
| Error | Safe category and optional retry delay. Categories include authentication, unsupported capability, timeout, rate limit, transient upstream failure and invalid structured output. No raw upstream payload. |

Prefer native structured output when supported. Other supported models may return a single JSON value which is parsed and validated with the same schema. Unsupported schema capability is explicit. A schema-valid result must still pass domain checks such as evidence reference validation. Provider-specific types and error payloads stay inside adapters.

The routing layer enforces an overall deadline and a bounded call budget across the primary provider and fallback. Each call is counted, including calls that fail or time out. Retry only timeout, rate-limit and transient upstream errors when time and budget remain. A configured fallback may receive the same sanitized request after an eligible primary failure. Enabling fallback explicitly authorizes sending that request to the named provider. Credential errors, policy failures and invalid structured output do not trigger fallback. Exact timeout and call-limit defaults are set during M1 configuration design. Vendor capability and behavioral parity are verified during M2.
