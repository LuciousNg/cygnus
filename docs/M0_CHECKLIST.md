# M0 Checklist

This is the owner review entry point. The evidence matrix describes the current design or the next place to verify it. The original acceptance checkboxes follow the matrix and remain reserved for owner review.

## Evidence by checklist item

| Criterion | Review status | Evidence | Decision or verification milestone |
|---|---|---|---|
| Product vision and target users approved | Owner decision | [Vision and target users](PRODUCT.md#vision) | Confirm the maintainer and small-team audience. |
| Primary user journey approved | Owner decision | [Primary user journey](PRODUCT.md#primary-user-journey) | Confirm the report, local validation and approved publication flow. |
| Product boundaries and out-of-scope items approved | Owner decision | [MVP use cases](PRODUCT.md#mvp-scope-and-use-cases), [requirements](REQUIREMENTS.md#out-of-scope-for-the-first-product-version) | Confirm the proposed MVP and evaluation cohort. |
| Success signals defined | Design documented | [Proposed success measures](PRODUCT.md#proposed-success-measures) | Review targets and denominators in M0. Collect diagnosis and repair baselines in M2/M3 and full evaluation in M5. |
| Modular monolith accepted | Owner decision | [ADR 0001](adr/0001-modular-monolith.md) | Accept or revise the Proposed layout and dependency direction. |
| Workflow and state design reviewed | Design documented | [Workflow](ARCHITECTURE.md#workflow), [stage outcomes](ARCHITECTURE.md#stage-outcomes) | Review state ownership and terminal outcomes in M0. Exercise transitions in M2–M4. |
| Module boundaries and dependency rules reviewed | Design documented | [Dependency rules and contracts](MODULE_DESIGN.md#dependency-rules) | Review boundaries in M0. Verify wiring and isolation through M1 foundation checks. |
| GitHub integration boundary reviewed | Owner decision | [M2/M4 scope](GITHUB_INTEGRATION.md#m2-and-m4-scope), [ADR 0003](adr/0003-human-approved-pr.md) | Confirm read-only diagnosis coverage and same-repository branch-push publication. Verify in M2/M4. |
| Persistence and observability approach reviewed | Design documented | [State persistence and observability](ARCHITECTURE.md#state-persistence), [data lifetime](DATA_HANDLING.md#data-lifetime) | Review authoritative state and safe event fields. Qualify recovery and retention in M2–M5. |
| Provider interface contract defined | Design documented | [LLM contract](MODULE_DESIGN.md#llm-provider), [ADR 0002](adr/0002-llm-provider-abstraction.md) | Accept adapter boundary in M0. Exercise with fakes in M1. |
| Initial providers confirmed | Owner decision | [Provider qualification order](MODULE_DESIGN.md#llm-provider), [stack](TECH_STACK.md#provider-strategy) | Confirm Anthropic first and the proposed initial provider set. Check actual models in M2. |
| Structured output strategy defined | Design documented | [Schema handling](MODULE_DESIGN.md#llm-provider) | M2 verifies native structured output and the qualified JSON path. |
| Timeout, retry, fallback, and usage handling defined | Design documented | [Call semantics](MODULE_DESIGN.md#llm-provider), [fallback policy](DATA_HANDLING.md#fallback-authorization) | Review semantics in M0, choose numeric defaults in M1 and qualify real behavior in M2. |
| Threat model reviewed | Design documented | [Threats](SECURITY.md#threats), [sandbox refusal gates](SECURITY.md#refusal-and-publication-gates) | Review threats in M0. Verify effective controls in M2–M5. |
| Secret handling and redaction policy defined | Design documented | [Destinations and screening](DATA_HANDLING.md#allowed-destinations), [verification scenarios](DATA_HANDLING.md#milestone-verification-scenarios) | Confirm fail-closed policy in M0. Collect evidence in M2–M5. |
| Patch path and scope policy defined | Design documented | [Identity and scope checks](PATCH_LIFECYCLE.md#candidate-identity-and-validation-binding), [acceptance cases](PATCH_LIFECYCLE.md#m3-and-m4-acceptance-cases) | Confirm byte identity and handoff rules in M0. Verify apply and reconstruction in M3/M4. |
| Sandbox isolation requirements defined | Design documented | [Accepted ADR 0004](adr/0004-disposable-sandbox.md), [runtime evidence](SECURITY.md#runtime-evidence-required) | Qualify the accepted profile in M3. |
| Initial sandbox profile and refusal policy accepted for M3 qualification | Later verification | [Accepted ADR 0004](adr/0004-disposable-sandbox.md), [refusal gates](SECURITY.md#refusal-and-publication-gates) | The owner approved the design. M3 must qualify the runtime and check refusal paths. |
| GitHub permissions and approval policy defined | Owner decision | [Permissions](GITHUB_INTEGRATION.md#github-permissions), [approval and publication](GITHUB_INTEGRATION.md#publication-approval) | Accept Proposed ADR 0003 and confirm recovery rules. Exercise missing permissions and approval in M4. |
| Tech stack accepted | Owner decision | [Proposed stack](TECH_STACK.md#proposed-stack) | Confirm stack selection. Qualify pinned versions and create the lockfile in M1. |
| Repository structure accepted | Owner decision | [Source layout](MODULE_DESIGN.md#proposed-source-layout), [package metadata](../pyproject.toml) | Confirm the current scaffold and module boundaries. Verify installed entrypoint in M1. |
| ADRs reviewed and accepted | Owner decision | [Decision register](#owner-decisions) | ADRs 0001–0003 remain Proposed. ADR 0004 records the owner's earlier acceptance. |
| M1-M5 acceptance criteria accepted | Owner decision | [Milestone exit evidence](ROADMAP.md#evidence-required-at-each-milestone-exit) | Review the observable outcomes and failure evidence now. Execute at each respective milestone. |
| No unresolved foundational decision blocks M1 | Owner decision | [M0 blockers and deferred evidence](#m0-blockers-and-deferred-evidence) | Confirm the decisions affecting foundation before closing M0. |
| M0 accepted by project owner | Owner decision | [Decision register](#owner-decisions), [M0 exit decision](#m0-exit-decision) | Record explicit owner acceptance of the M0 package. |
| Explicit authorization received to begin M1 | Owner decision | [M0 exit decision](#m0-exit-decision), [M1 scope](ROADMAP.md#m1--project-foundation) | Receive separate authorization after M0 is accepted. |

## Owner decisions

| Decision group | Status and question |
|---|---|
| Product and milestones | Proposed. Approve the initial use cases, evaluation cohort, metric targets and M1–M5 evidence requirements? |
| Architecture and stack | [ADR 0001](adr/0001-modular-monolith.md) Proposed. Approve the modular monolith, dependency rules, repository layout, stack and SQLite/state ownership contract? |
| Provider contract | [ADR 0002](adr/0002-llm-provider-abstraction.md) Proposed. Approve LiteLLM behind adapters, Anthropic-first qualification and the shared deadline, call budget and explicit fallback semantics? |
| Data, patch and GitHub policy | [ADR 0003](adr/0003-human-approved-pr.md) Proposed. Approve the data screening and byte-exact candidate proposals, and the same-repository branch-push write scope with approval before the scoped commit? |
| Sandbox | [ADR 0004](adr/0004-disposable-sandbox.md) Accepted by the owner. The host/runtime decision is recorded. Its implementation and runtime qualification are M3 evidence. |

## M0 blockers and deferred evidence

The open owner decisions above block recording M0 acceptance. The review found no additional foundation design gap beyond those decisions. Provider/time-budget defaults and initial CI enforcement belong to M1. Provider compatibility belongs to M2. Sandbox and patch enforcement belong to M3, publication behavior to M4, and measured product results and retention to M5. These future checks do not count as missing M0 runtime evidence.

The current Quality run is red. [Verified CI findings and one proposed correction](M0_CI_FINDINGS.md) record the exact commit, first failing step and the future M1 test gate. This is a known scaffold issue for a separately authorized workflow change. A passing required Quality run is M1 exit evidence. M1 requires separate owner authorization after M0 acceptance.

## Product
- [ ] Product vision and target users approved.
- [ ] Primary user journey approved.
- [ ] Product boundaries and out-of-scope items approved.
- [ ] Success signals defined.

## Architecture
- [ ] Modular monolith accepted.
- [ ] Workflow and state design reviewed.
- [ ] Module boundaries and dependency rules reviewed.
- [ ] GitHub integration boundary reviewed.
- [ ] Persistence and observability approach reviewed.

## LLM
- [ ] Provider interface contract defined.
- [ ] Initial providers confirmed.
- [ ] Structured output strategy defined.
- [ ] Timeout, retry, fallback, and usage handling defined.

## Security
- [ ] Threat model reviewed.
- [ ] Secret handling and redaction policy defined.
- [ ] Patch path and scope policy defined.
- [ ] Sandbox isolation requirements defined.
- [ ] Initial sandbox profile and refusal policy accepted for M3 qualification.
- [ ] GitHub permissions and approval policy defined.

## Delivery
- [ ] Tech stack accepted.
- [ ] Repository structure accepted.
- [ ] ADRs reviewed and accepted.
- [ ] M1-M5 acceptance criteria accepted.
- [ ] No unresolved foundational decision blocks M1.

## M0 exit decision
- [ ] M0 accepted by project owner.
- [ ] Explicit authorization received to begin M1.
