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
| CI reader | Repository selector and run ID → verified run identity and screened evidence or typed failure | GitHub adapter owns HTTP, credentials and bounded raw capture. Evidence handling owns normalization and screening before workflow admission. [GitHub integration](GITHUB_INTEGRATION.md) · [Screening boundaries](DATA_HANDLING.md#screening-at-each-boundary) |
| LLM provider | Provider-neutral request → validated structured value and usage, or typed error | Provider adapter owns vendor translation. Core owns diagnosis and patch policy. |
| Patch workspace | Verified base and exact checked diff → applied manifest, full result tree and matching snapshot | Git adapter measures the resulting index and workspace. Core owns scope decisions. [Pre- and post-apply checks](PATCH_LIFECYCLE.md#checks-before-and-after-apply) |
| Sandbox runner | Verified snapshot reference and immutable locally authorized plan → bound command outcomes, screened output and cleanup status | Sandbox verifies read-only input and source integrity, owns attempt cleanup and screens capture. Docker adapter owns runtime translation. |
| Run store | Run state, transition and artifact metadata → durable record or typed storage error | SQLite adapter owns transactions. Application owns state transitions. |
| PR publisher | Durable eligible candidate and result, approved target and publication record → PR identity or typed failure | Application owns approval, reconstruction checks and reconciliation decisions. Git and GitHub adapters own mechanics. [M3 handoff and M4 reconstruction](PATCH_LIFECYCLE.md#m3-handoff-and-m4-reconstruction) |

### LLM provider

The M1 interface defines the contract and validates provider configuration. M2 adds routing, concrete calls and normalized responses for supported provider/model pairs.

| Type | Required data |
|---|---|
| Request | Internal run ID for correlation, destination from validated config, bounded screened messages with roles, response schema, deadline and output limit. Send only allowlisted request content. The adapter handles authentication separately. |
| Success | Schema-validated and screened value, actual provider and model, latency, and input/output usage when reported. Missing usage is unknown. |
| Error | Safe category and optional retry delay. Categories include authentication, unsupported capability, timeout, rate limit, transient upstream failure, invalid structured output and policy denial. Omit raw upstream payloads. |

Prefer native structured output when supported. Other supported models may return a single JSON value which is parsed and validated with the same schema. Unsupported schema capability is explicit. A schema-valid result must still pass domain checks such as evidence reference validation. Provider-specific types and error payloads stay inside adapters.

The routing layer enforces an overall deadline and a bounded call budget across the primary provider and fallback. Each call is counted, including calls that fail or time out. Retry only timeout, rate-limit and transient upstream errors when time and budget remain. An explicitly enabled and named fallback may receive the same eligible screened task content after an eligible primary failure, subject to destination authorization and final screening. Credential errors, policy failures and invalid structured output do not trigger fallback. [Fallback authorization and payload limits](DATA_HANDLING.md#fallback-authorization)

| Decision stage | Provider contract |
|---|---|
| M0 owner decision | Accept a common interface with LiteLLM behind adapters. Propose Anthropic as the first M2 qualification target, followed by OpenAI and Gemini. This order concerns qualification only. Each run uses the primary provider/model chosen in configuration and fallback requires an explicitly authorized destination. |
| M0 semantics | Normalize authentication, unsupported capability, timeout, rate limit, transient upstream failure, invalid structured output and policy denial. Use schema validation for every success path and preserve domain checks. A monotonic request deadline bounds primary, retry delays and fallback. Reserve one unit of the shared call budget before each dispatch, including calls that time out. Hidden adapter retries must be disabled or counted. Respect a retry delay only within remaining time and budget. Missing provider usage stays unknown and is never counted as zero or presented as a complete cost total. |
| M1 configuration | Defaults are 30 seconds (1–300), 1,024 output tokens (1–32,768), and 3 total calls (1–10). Validate the interface through a fake adapter. Routing and live-provider capability are M2 work. |
| M2 qualification | Record a compatibility matrix for selected provider/model pairs covering structured output, response and error normalization, timeout, observed usage fields and fallback behavior. Enable only supported combinations and report unsupported capabilities explicitly. |
