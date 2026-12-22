# M0 Checklist

The documents below are ready for design review. Checkboxes record review and acceptance.

| Review area | Evidence |
|---|---|
| Product and scope | [Product definition](PRODUCT.md), [requirements](REQUIREMENTS.md) |
| Workflow, state and dependency boundaries | [Architecture](ARCHITECTURE.md), [module contracts](MODULE_DESIGN.md) |
| Provider and stack | [Provider contract](MODULE_DESIGN.md#llm-provider), [technology stack](TECH_STACK.md) |
| Patch lifecycle and safety | [State transitions](PATCH_LIFECYCLE.md#state-transitions), [candidate identity](PATCH_LIFECYCLE.md#candidate-identity-and-validation-binding), [acceptance cases](PATCH_LIFECYCLE.md#m3-and-m4-acceptance-cases), [decisions to review](PATCH_LIFECYCLE.md#decisions-to-review), [security design](SECURITY.md#patch-safety) |
| Data flow and screening | [Destination matrix](DATA_HANDLING.md#allowed-destinations), [boundary checks](DATA_HANDLING.md#screening-at-each-boundary), [fallback authorization](DATA_HANDLING.md#fallback-authorization), [M2–M5 verification scenarios](DATA_HANDLING.md#milestone-verification-scenarios) |
| GitHub milestone scope and approval | [M2/M4 behavior matrix](GITHUB_INTEGRATION.md#m2-and-m4-scope), [permissions](GITHUB_INTEGRATION.md#github-permissions), [approval and publication](GITHUB_INTEGRATION.md#publication-approval), [acceptance scenarios](GITHUB_INTEGRATION.md#m2-and-m4-acceptance-scenarios) |
| Initial sandbox profile | [Proposed ADR 0004 and alternatives](adr/0004-disposable-sandbox.md), [refusal and publication gates](SECURITY.md#refusal-and-publication-gates), [sample configuration follow-up](SECURITY.md#sample-configuration-follow-up) |
| Sandbox evidence | [Official documentation findings](SECURITY.md#verified-through-documentation), [M3 runtime evidence and refusal matrix](SECURITY.md#runtime-evidence-required) |
| Significant decisions | [Modular monolith](adr/0001-modular-monolith.md), [provider abstraction](adr/0002-llm-provider-abstraction.md), [human approval](adr/0003-human-approved-pr.md), [disposable sandbox](adr/0004-disposable-sandbox.md) |
| Milestone acceptance | [Roadmap](ROADMAP.md) |

Review the proposed same-repository push scope, the supported sandbox host profile, and the approval bound to a specific patch and target commit. Runtime limits, provider defaults and retention settings are verified at the milestone that implements them.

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
