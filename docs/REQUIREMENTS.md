# Requirements

## Functional requirements

### FR-01: CLI
- Provide a CLI as the primary interface.
- Provide commands for configuration validation, run execution, run inspection, and help.
- Return meaningful exit codes for success, validation failure, and execution failure.

### FR-02: Repository and CI context
- Support GitHub repositories as the first integration.
- Identify the repository, workflow run, selected attempt and exact CI commit SHA.
- Retrieve relevant workflow/job logs and metadata.
- Verify repository identity and commit context before processing. End M2 with a report using read-only GitHub credentials. [Run eligibility](GITHUB_INTEGRATION.md#m2-and-m4-scope)

### FR-03: Log handling
- Normalize log data.
- Remove or mask likely credentials and secrets before sending content to an LLM.
- Preserve enough context to support diagnosis.
- Record what data was processed without storing secrets.

### FR-04: Diagnosis
- Return structured diagnosis data: summary, likely root cause, evidence, affected files or components, confidence, and suggested next action.
- Validate model output against a schema.
- Distinguish insufficient evidence from a confident diagnosis.

### FR-05: Patch generation
- Generate patches in a constrained, reviewable format.
- Validate patch syntax and path scope before application.
- Reject paths outside the configured workspace and prohibited paths.
- Keep a record of the patch and its relationship to the diagnosis.

### FR-06: Validation
- Run configured checks in a disposable sandbox.
- Enforce time and resource limits.
- Capture command exit status and bounded output.
- Retry only within configured limits.
- Preserve the original workspace.

### FR-07: GitHub output
- Require explicit approval for this invocation before creating a scoped publication commit, obtaining a write credential, publishing a repair branch or creating a Pull Request.
- Publish only an eligible same-repository branch push using the exact approved candidate, validation result and target. Recheck the run, target and repair ref before writes. Allow read-only reconciliation and require confirmation before remaining writes in a later invocation. [Publication approval](GITHUB_INTEGRATION.md#publication-approval)
- Include diagnosis, validation summary, and relevant run metadata in the PR.
- Never merge automatically.

### FR-08: Multi-provider LLM
- Support Anthropic, OpenAI, and Google Gemini through a common internal interface.
- Allow provider and model selection through configuration.
- Normalize errors, timeouts, structured outputs, and usage metadata.
- Make fallback behavior explicit and configurable.

### FR-09: History
- Persist run metadata and status locally.
- Allow users to inspect previous runs.
- Do not persist raw secrets or unnecessary sensitive log content.

## Non-functional requirements

- Security: least privilege and safe-by-default execution.
- Reliability: bounded retries, explicit states, deterministic validation.
- Maintainability: modular architecture and typed interfaces.
- Extensibility: new providers and CI integrations should not require changes to core diagnosis logic.
- Observability: each run should have an identifier and structured event trail.
- Usability: CLI errors should explain the problem and a practical next step.
- Cost awareness: track provider usage and support configurable limits.

## Out of scope for the first product version

- Automatic PR merge.
- Broad support for every CI provider.
- Web dashboard.
- Autonomous production deployment.
- Arbitrary execution of commands suggested by an LLM without policy checks.
- Training or fine-tuning a custom foundation model.

## Acceptance principles

A feature is not complete merely because its happy path works. It must include validation, failure handling, tests, and documentation appropriate to its risk.
