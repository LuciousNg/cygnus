# M0 Checklist

The owner accepted the M0 design and the decisions below. The checkboxes record design acceptance. Runtime verification remains at M1–M5. Separate authorization to begin M1 is pending.

## Evidence by checklist item

| Criterion | Review status | Evidence | Decision or verification milestone |
|---|---|---|---|
| Product vision and target users approved | Accepted | [Vision and target users](PRODUCT.md#vision) | Individual maintainers and small teams running GitHub Actions. |
| Primary user journey approved | Accepted | [Primary user journey](PRODUCT.md#primary-user-journey) | Report, local validation, and publication after approval. |
| Product boundaries and out-of-scope items approved | Accepted | [MVP use cases](PRODUCT.md#mvp-scope-and-use-cases), [requirements](REQUIREMENTS.md#out-of-scope-for-the-first-product-version) | Controlled Python test and build failures. |
| Success signals defined | Design accepted | [Proposed success measures](PRODUCT.md#proposed-success-measures) | Evaluation targets and denominators accepted. Collect diagnosis and repair baselines in M2/M3 and full evaluation in M5. |
| Modular monolith accepted | Accepted | [ADR 0001](adr/0001-modular-monolith.md) | Modular monolith and dependency direction accepted. |
| Workflow and state design reviewed | Design accepted | [Workflow](ARCHITECTURE.md#workflow), [stage outcomes](ARCHITECTURE.md#stage-outcomes) | Exercise transitions in M2–M4. |
| Module boundaries and dependency rules reviewed | Design accepted | [Dependency rules and contracts](MODULE_DESIGN.md#dependency-rules) | Verify wiring and isolation through M1 foundation checks. |
| GitHub integration boundary reviewed | Accepted | [M2/M4 scope](GITHUB_INTEGRATION.md#m2-and-m4-scope), [ADR 0003](adr/0003-human-approved-pr.md) | Verify read-only diagnosis and same-repository branch-push publication in M2/M4. |
| Persistence and observability approach reviewed | Design accepted | [State persistence and observability](ARCHITECTURE.md#state-persistence), [data lifetime](DATA_HANDLING.md#data-lifetime) | Qualify recovery and retention in M2–M5. |
| Provider interface contract defined | Design accepted | [LLM contract](MODULE_DESIGN.md#llm-provider), [ADR 0002](adr/0002-llm-provider-abstraction.md) | Exercise with fakes in M1. |
| Initial providers confirmed | Accepted | [Provider qualification order](MODULE_DESIGN.md#llm-provider), [stack](TECH_STACK.md#provider-strategy) | Anthropic first, then OpenAI and Gemini. Qualify actual models in M2. |
| Structured output strategy defined | Design accepted | [Schema handling](MODULE_DESIGN.md#llm-provider) | M2 verifies native structured output and the qualified JSON path. |
| Timeout, retry, fallback, and usage handling defined | Design accepted | [Call semantics](MODULE_DESIGN.md#llm-provider), [fallback policy](DATA_HANDLING.md#fallback-authorization) | Choose numeric defaults in M1 and qualify real behavior in M2. |
| Threat model reviewed | Design accepted | [Threats](SECURITY.md#threats), [sandbox refusal gates](SECURITY.md#refusal-and-publication-gates) | Verify effective controls in M2–M5. |
| Secret handling and redaction policy defined | Design accepted | [Destinations and screening](DATA_HANDLING.md#allowed-destinations), [verification scenarios](DATA_HANDLING.md#milestone-verification-scenarios) | Collect evidence in M2–M5. |
| Patch path and scope policy defined | Design accepted | [Identity and scope checks](PATCH_LIFECYCLE.md#candidate-identity-and-validation-binding), [acceptance cases](PATCH_LIFECYCLE.md#m3-and-m4-acceptance-cases) | Verify apply and reconstruction in M3/M4. |
| Sandbox isolation requirements defined | Design accepted | [Accepted ADR 0004](adr/0004-disposable-sandbox.md), [runtime evidence](SECURITY.md#runtime-evidence-required) | Qualify the accepted profile in M3. |
| Initial sandbox profile and refusal policy accepted for M3 qualification | Accepted | [Accepted ADR 0004](adr/0004-disposable-sandbox.md), [refusal gates](SECURITY.md#refusal-and-publication-gates) | The owner approved the design. M3 must qualify the runtime and check refusal paths. |
| GitHub permissions and approval policy defined | Accepted | [Permissions](GITHUB_INTEGRATION.md#github-permissions), [approval and publication](GITHUB_INTEGRATION.md#publication-approval) | Exercise missing permissions and approval in M4. |
| Tech stack accepted | Accepted | [Proposed stack](TECH_STACK.md#proposed-stack) | Qualify pinned versions and create the lockfile in M1. |
| Repository structure accepted | Accepted | [Source layout](MODULE_DESIGN.md#proposed-source-layout), [package metadata](../pyproject.toml) | Verify installed entrypoint in M1. |
| ADRs reviewed and accepted | Accepted | [Decision register](#owner-decisions) | ADRs 0001–0004 are Accepted. The owner accepted ADR 0004 before closing M0. |
| M1-M5 acceptance criteria accepted | Accepted | [Milestone exit evidence](ROADMAP.md#evidence-required-at-each-milestone-exit) | Collect evidence at each respective milestone. |
| No unresolved foundational decision blocks M1 | Accepted | [M0 blockers and deferred evidence](#m0-blockers-and-deferred-evidence) | The remaining gate is separate authorization to begin M1. |
| M0 accepted by project owner | Accepted | [Decision register](#owner-decisions), [M0 exit decision](#m0-exit-decision) | Owner acceptance recorded in this checklist. |
| Explicit authorization received to begin M1 | Pending owner authorization | [M0 exit decision](#m0-exit-decision), [M1 scope](ROADMAP.md#m1--project-foundation) | Receive separate authorization after M0 is accepted. |

## Owner decisions

| Decision group | Accepted decision |
|---|---|
| Product and milestones | Initial use cases, controlled Python evaluation cohort, proposed measurement targets and M1–M5 evidence requirements. |
| Architecture and stack | [ADR 0001](adr/0001-modular-monolith.md) Modular monolith, dependency rules, repository layout, stack and SQLite/state ownership contract. |
| Provider contract | [ADR 0002](adr/0002-llm-provider-abstraction.md) LiteLLM behind adapters, Anthropic-first qualification followed by OpenAI and Gemini, shared deadline and call budget, and explicit fallback authorization. |
| Data, patch and GitHub policy | [ADR 0003](adr/0003-human-approved-pr.md) Fail-closed data screening, byte-exact candidate identity, and publication limited to eligible same-repository branch pushes with approval before the scoped commit and any remote write. |
| Sandbox | [ADR 0004](adr/0004-disposable-sandbox.md) Accepted by the owner. The host/runtime decision is recorded. Its implementation and runtime qualification are M3 evidence. |

## M0 blockers and deferred evidence

The owner resolved the design decisions above and accepted M0. No foundational design decision remains open. Provider/time-budget defaults and initial CI enforcement belong to M1. Provider compatibility belongs to M2. Sandbox and patch enforcement belong to M3, publication behavior to M4, and measured product results and retention to M5. These future checks do not count as missing M0 runtime evidence.

[CI findings](M0_CI_FINDINGS.md) record the historical failure and the M0-only workflow correction in c4d4831. This review did not verify a GitHub run at that commit. A passing required Quality run with real tests remains M1 exit evidence. M1 requires separate owner authorization.

## Product
- [x] Product vision and target users approved.
- [x] Primary user journey approved.
- [x] Product boundaries and out-of-scope items approved.
- [x] Success signals defined.

## Architecture
- [x] Modular monolith accepted.
- [x] Workflow and state design reviewed.
- [x] Module boundaries and dependency rules reviewed.
- [x] GitHub integration boundary reviewed.
- [x] Persistence and observability approach reviewed.

## LLM
- [x] Provider interface contract defined.
- [x] Initial providers confirmed.
- [x] Structured output strategy defined.
- [x] Timeout, retry, fallback, and usage handling defined.

## Security
- [x] Threat model reviewed.
- [x] Secret handling and redaction policy defined.
- [x] Patch path and scope policy defined.
- [x] Sandbox isolation requirements defined.
- [x] Initial sandbox profile and refusal policy accepted for M3 qualification.
- [x] GitHub permissions and approval policy defined.

## Delivery
- [x] Tech stack accepted.
- [x] Repository structure accepted.
- [x] ADRs reviewed and accepted.
- [x] M1-M5 acceptance criteria accepted.
- [x] No unresolved foundational decision blocks M1.

## M0 exit decision
- [x] M0 accepted by project owner.
- [ ] Explicit authorization received to begin M1.
