# Architecture

## Architectural style

Use a modular monolith with explicit boundaries. A single Python application is sufficient for the initial product. Avoid microservices until a measured need exists.

## High-level layers

1. CLI: parses commands and presents results.
2. Application: coordinates use cases and dependencies.
3. Core: workflow state, diagnosis, patch policy, and validation decisions.
4. Adapters: LLM providers, GitHub, Git, Docker, and storage.
5. Infrastructure: configuration, logging, and runtime support.

```mermaid
flowchart LR
    CLI[CLI] --> App[Application use cases]
    App --> Core[Core workflow and policies]
    App --> Ports[Adapter interfaces]
    Adapters[GitHub, Git, LLM, sandbox and storage adapters] -. implement .-> Ports
    App --> Runtime[Config and observability]
```

## Workflow

The workflow and contracts below are part of the accepted M0 design. Milestones implement the stages in order.

```mermaid
flowchart TD
    A[Resolve failed CI attempt] --> B[Fetch and sanitize logs]
    B --> C[Produce validated diagnosis]
    C -->|M2| R[Record report and outcome]
    C -->|M3 for eligible repair| D{Repair in scope and evidence sufficient?}
    D -->|No| R[Record report and outcome]
    D -->|Yes| E[Generate and check diff]
    E --> F[Apply and validate in disposable workspace]
    F -->|Retryable check failure with budget| C
    F -->|Checks passed| G[Persist validated result and report]
    E -->|Policy rejection| R
    F -->|Other failure| R
    G -->|M4 with separate explicit approval| H[Create scoped commit and recheck before writes]
```

| Node | Validated input | Output or transition |
|---|---|---|
| Resolve | User-selected repository and run ID, optionally an attempt number | Immutable CI identity and full head SHA. Record the origin ref when proved. Read-only eligibility and publication eligibility follow the [GitHub scope matrix](GITHUB_INTEGRATION.md#m2-and-m4-scope). |
| Read evidence | Verified run and attempt | Bounded screened excerpts with stable excerpt IDs, job identifiers and truncation markers, or a safe evidence/policy outcome. |
| Diagnose | Screened excerpts, permitted source context and screened validation feedback | Screened structured diagnosis, insufficient evidence or a typed policy failure. M2 ends with the local report. |
| Generate patch | Validated diagnosis and bounded source context from the verified SHA | Unified diff associated with the diagnosis and full SHA. Enabled from M3. |
| Check patch | Candidate diff, verified base and resolved policy | Frozen candidate with exact diff digest, actual manifest and result tree, or terminal rejection. [Patch lifecycle](PATCH_LIFECYCLE.md#state-transitions) |
| Validate | Frozen candidate's verified read-only snapshot and locally authorized validation plan | Outcomes bound to the candidate and plan. Passing checks, source integrity, confirmed cleanup and VM disposal, and durable persistence are required for M4 handoff. Eligible check failures may return to Diagnose. |
| Report | Outcome, bounded evidence and attempt summaries | Durable local report for successful and failed runs. A validated result may await publication. |
| Publish | Validated result, exact publication target and explicit approval for this invocation | Scoped commit, initial repair ref and PR after the corresponding checks. Return PR identity or a typed publication outcome. [Publication sequence](GITHUB_INTEGRATION.md#publication-sequence) |

Any node can terminate with a typed error. The coordinator records the stage and safe error category before returning a report if storage is available.

## Workflow state

Each node returns a typed result. The coordinator owns transitions, counters and persistence. Validate configuration, external responses used by the workflow and model outputs at their boundaries.

| State group | Fields and invariants |
|---|---|
| Identity | `run_id`, run-owning repository ID and slug, workflow run ID and attempt number, event, head repository ID when available, origin ref when proved, and CI head SHA. Identity is immutable once resolved. |
| Evidence and diagnosis | Bounded excerpt references. Diagnosis includes summary, likely cause, evidence references, affected components, confidence in [0, 1] and a suggested next action. Validate evidence references against the supplied excerpts. Missing evidence or confidence below the configured threshold yields `insufficient_evidence`. |
| Repair | Exact diff artifact reference and digest, patch base SHA, applied manifest, result tree, policy revision, and plan/result identities. [Candidate identity and validation binding](PATCH_LIFECYCLE.md#candidate-identity-and-validation-binding) |
| Control | Current stage, workflow outcome, repair attempts used and limit, elapsed time and typed error history. Each repair attempt starts from the verified base snapshot. |
| Publication | Approved PR base ref and expected SHA, repair ref and scoped head commit SHA when known, approval scope for the current invocation, write intents, operation state and PR identifier. Changes to approved inputs invalidate the approval. [Approval binding](GITHUB_INTEGRATION.md#publication-approval) |

The application admits only screened, typed values and approved artifact references into workflow state. Raw capture, URLs and credentials stay in their adapters. Model outputs never select executable commands or grant permissions. [Allowed destinations and screening boundaries](DATA_HANDLING.md)

## Important boundaries

- Core workflow code must not import provider-specific SDKs.
- Core diagnosis and patch policy must not depend on GitHub API response objects.
- Sandbox execution must be behind an interface.
- Git operations must be explicit and scoped to a temporary worktree or workspace.
- Persistent storage must not become the source of truth for secrets.

## Failure handling

### Stage outcomes

The coordinator is the sole writer of a run's logical state. Nodes return typed results and adapters return observations. A report can be read without resuming the workflow. Terminal outcomes for one stage do not grant authority for the next.

| Stage | Successful completion | Other outcomes |
|---|---|---|
| Diagnosis (M2) | Durable diagnosis with screened evidence references | Ineligible CI attempt, insufficient evidence, policy block, typed execution or storage failure, cancellation or interruption. |
| Repair and validation (M3) | Durable eligible candidate and result after confirmed cleanup and VM disposal | Patch or policy rejection, check failure with no eligible retry left, sandbox or cleanup failure, interruption or storage failure. An interrupted attempt never inherits a passing result. |
| Publication (M4) | Confirmed PR identity and recorded status | Approval required or declined, stale target or invalid binding, rejected write, confirmed partial result, or ambiguous write. Partial and ambiguous states permit read-only reconciliation. Later writes require fresh approval. |

Represent failures with typed categories, such as:
- authentication
- repository_not_found
- workflow_run_not_found
- log_fetch
- provider_timeout
- provider_rate_limit
- invalid_model_output
- insufficient_evidence
- sensitive_data_blocked
- data_screening_failed
- patch_rejected
- sandbox_start
- validation_failed
- github_write
- approval_required

Keep transport retries separate from repair attempts. A transient provider or read error may be retried within its call and run limits. Only an ordinary completed nonzero check with usable screened evidence, confirmed attempt cleanup and remaining budget can trigger a new full diff against the same base. `agent.max_retries` counts repair attempts after the first candidate. [Repair transitions](PATCH_LIFECYCLE.md#state-transitions) · [Publication reconciliation](GITHUB_INTEGRATION.md#partial-and-ambiguous-outcomes)

## State persistence

Persist the run revision, allowlisted transition, typed outcome and attempt counters together in SQLite. Update against the expected prior revision so concurrent or stale results cannot replace newer state. Record verified identities, usage and safe artifact references. Keep screened report evidence and exact screened candidates in access-restricted local artifacts. Verify an artifact is durable before persisting an eligible reference to it. A crash before that transaction leaves no eligible result. Record write intent before each GitHub write and reconcile an uncertain effect before resuming. [Data lifetime and M5 retention](DATA_HANDLING.md#data-lifetime)

## Observability contract

Issue a local run ID at entry and carry it through stage transitions and safe adapter events. Emit stage, outcome, attempt or call ordinal when applicable, timestamp, elapsed duration and a typed error category. Record selection of fallback, budget exhaustion, usage availability, and cleanup or reconciliation status when applicable. The CLI renders the same safe outcome and any allowed report reference. Logs are operational evidence. SQLite is the durable authority for workflow and publication state. Event schema and CLI representation are specified in M1 within the [destination allowlist](DATA_HANDLING.md#allowed-destinations).
