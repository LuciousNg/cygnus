# ADR 0003: Require human approval before publication

- Status: Proposed
- Date: 2026-12-22

## Context
Model-generated changes can be incorrect even when tests pass. The product should not silently publish or merge changes.

## Decision

Propose a single explicit publication gate per invocation. M2 reads a verified failed attempt and reports the diagnosis using read-only credentials. M3 can prepare and validate a local candidate. M4 may publish only from the latest completed failed attempt of a verified same-repository branch push whose original branch still points to the failed SHA. The candidate must pass validation under the approved sandbox profile.

Show and bind the approval to the repository, local run and GitHub run/attempt, CI and patch base SHAs, PR target ref/SHA, intended repair ref, exact patch digest, and validation plan and durable result. Scope the approval to the displayed operations. After approval, build one scoped local commit in an isolated workspace. Only after approval and rechecks may Cygnus obtain a write credential, publish one new repair branch and create one PR targeting the original branch in the same repository.

Recheck eligibility before the first remote write and immediately before PR creation. Changed approval inputs invalidate approval, and any later invocation needs fresh confirmation for remaining writes. Reconciliation can read branch and PR state without approval. A partial or ambiguous result stops further writes until reconciled. Branch and PR updates, remote cleanup and merge are outside the approval scope. Read-back detects observed drift without providing an atomic guarantee across Git and GitHub. [Detailed GitHub scope, permissions and sequence](../GITHUB_INTEGRATION.md)

## Consequences

One confirmation covers both listed writes in a normal invocation. Approval before the scoped commit makes the local publication boundary explicit while allowing M3 to validate the exact patch. Saving the commit identity and reconciling read-only supports recovery without overwriting an existing ref or recreating a known PR. Recovery may require another confirmation and leave a partial branch for the operator to review. PR and fork events stay diagnosis-only until the owner approves a separate write policy.
