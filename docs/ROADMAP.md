# Roadmap

## M0 — Research & Architecture
Goal: establish a coherent product and technical design before implementation.

Status: accepted by the owner. The owner separately authorized M1.

- [x] Product vision, users, boundaries, and use cases.
- [x] Functional and non-functional requirements.
- [x] Architecture and workflow diagrams.
- [x] Agent state and node contracts.
- [x] Multi-provider abstraction design.
- [x] Patch lifecycle design.
- [x] Sandbox and threat model.
- [x] GitHub integration and permission model.
- [x] Module boundaries and dependency rules.
- [x] ADRs for significant decisions.
- [x] Acceptance criteria for all milestones.

Exit criteria: design documents are consistent, key risks are addressed, and M1 can begin without unresolved foundational decisions. See the [M0 review checklist](M0_CHECKLIST.md) for review evidence and owner approval.

## M1 — Project Foundation
Goal: establish a maintainable Python and CLI foundation.

Status: active. [Local development and verification commands](../README.md#run-the-quality-checks). A GitHub Quality run on the M1 changes is still pending verification.

- [ ] Initialize package with uv and `src/` layout.
- [ ] Add CLI entrypoint and help.
- [ ] Add config schema and validation.
- [ ] Add structured logging and run IDs.
- [ ] Add provider interface and configuration.
- [ ] Add test, lint, and type-check workflows.
- [ ] Add baseline documentation.

Exit criteria: CLI help works through the installed entrypoint. Valid config loads and invalid config returns a typed, actionable error and nonzero exit. Structured events carry the run ID without exposing credentials. The provider contract can be exercised through a fake implementation, and CI quality checks pass.

## M2 — Core Agent & Diagnosis
Goal: diagnose a CI failure from sanitized logs.

- [ ] Define typed AgentState.
- [ ] Build explicit workflow graph.
- [ ] Fetch workflow metadata and logs.
- [ ] Sanitize and bound log content.
- [ ] Implement provider routing.
- [ ] Implement structured diagnosis.
- [ ] Validate model output.
- [ ] Add bounded retry policy and error history.
- [ ] Add unit and integration tests.

Exit criteria: a controlled fixture and a supported GitHub run produce a schema-validated diagnosis and redacted report with evidence references using read-only GitHub credentials. Tests cover the [M2 scope matrix](GITHUB_INTEGRATION.md#m2-and-m4-scope), insufficient evidence, redaction, malformed model output and bounded provider calls.

## M3 — Patch & Sandbox Engine
Goal: generate and validate a safe patch.

- [ ] Define patch contract.
- [ ] Generate unified diff.
- [ ] Validate patch syntax and paths.
- [ ] Create disposable workspace.
- [ ] Implement restricted Docker execution.
- [ ] Enforce timeout and resource limits.
- [ ] Capture validation result.
- [ ] Implement bounded repair retry.
- [ ] Preserve original workspace and clean up artifacts.
- [ ] Add adversarial and failure-path tests.

Exit criteria: an allowed patch passes configured checks in the supported sandbox profile. Tests demonstrate rejection of disallowed paths, resource and time limits, cleanup on failure, and preservation of the user's working tree.

## M4 — GitHub Integration
Goal: deliver validated repairs as reviewable Pull Requests.

- [ ] Implement authentication.
- [ ] Verify repository, workflow run, and commit SHA.
- [ ] Present the exact candidate and require approval before preparing the publication commit or loading a write credential.
- [ ] Apply only approved patch changes.
- [ ] Commit scoped changes.
- [ ] Push a new repair ref and create a PR after the required rechecks.
- [ ] Include diagnosis and validation evidence.
- [ ] Test permissions, stale runs, and API failures.

Exit criteria: in a controlled repository, an eligible and approved candidate from a same-repository branch push creates one reviewable PR without staging unrelated changes. Verify the [approval, stale attempt/target, permission and partial-write scenarios](GITHUB_INTEGRATION.md#m2-and-m4-acceptance-scenarios).

## M5 — Product Hardening
Goal: improve reliability, usability, and operational safety.

- [ ] Complete security acceptance tests.
- [ ] Harden provider timeout, rate-limit, and fallback handling under failure conditions.
- [ ] Add storage retention and run inspection.
- [ ] Add cost and usage reporting.
- [ ] Add end-to-end tests against controlled repositories.
- [ ] Improve CLI errors and documentation.
- [ ] Evaluate supported failure categories and limitations.
- [ ] Publish installation and configuration guidance.

Exit criteria: a clean install can follow the documented workflow against a controlled repository. The workflow reports provider usage and typed failure outcomes, enforces configured retention for local artifacts, and passes end-to-end and security acceptance tests.

The [data handling scenarios](DATA_HANDLING.md#milestone-verification-scenarios) assign screening, fallback, publication and retention checks to M2–M5.

## Evidence required at each milestone exit

These are implementation acceptance criteria. M0 reviews the design and does not execute these checks.

| Milestone | Observable result | Evidence to collect | Important failure cases |
|---|---|---|---|
| M1 | Fresh install from the committed lockfile. Installed CLI help works, valid config loads, invalid config exits nonzero, and a fake provider exercises the contract with correlated safe events. | Clean install transcript, CLI exit/status output, event examples, fake-provider tests and a Quality run with Ruff, mypy and mandatory Pytest collecting real tests. | Invalid config, credential leakage, unsupported provider configuration, missing tests and a failing required test. |
| M2 | A controlled fixture and a supported GitHub attempt produce a durable screened diagnosis with verifiable evidence IDs and read-only credentials. | Reports tied to exact attempts, tests for the GitHub/data matrices, provider/model qualification results and call/deadline traces. | Wrong identity or attempt, insufficient evidence versus screening block, malformed response, unauthorized fallback, exhausted call budget and unknown usage. |
| M3 | An allowed exact candidate passes the enrolled offline sandbox and becomes eligible only after source integrity, cleanup, VM disposal and durable storage are confirmed. | Qualified runtime inventory, candidate/plan/result binding, sandbox and patch matrix results, and proof the original working tree and index remain intact. | Scope traversal, manifest mismatch, source drift, timeout/resource limits, sensitive output, uncertain cleanup and interrupted persistence. |
| M4 | An approved eligible candidate creates one repair branch and one reviewable PR in a controlled repository. The scoped commit parent and tree match the verified base and M3 result. | Approval record, reconstruction evidence, GitHub read/write audit and read-back of ref and PR identity. | Missing approval, stale target or attempt, altered candidate or tree, missing permission, ambiguous branch/PR responses and partial publication across invocations. |
| M5 | A clean install follows the documented workflow on controlled repositories and exposes safe history, usage and retention behavior. | End-to-end/security results, expiry/disposal evidence, usage coverage and measured product outcomes for a declared cohort. | Unknown usage or incomplete cost estimates, expired or missing artifacts, provider disruptions, and unsafe debug or history output. |
