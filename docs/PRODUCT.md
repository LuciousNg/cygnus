# Product Definition

## Vision

Make CI/CD failure recovery faster and safer with a controlled AI agent that investigates failures, proposes repairs, validates them, and prepares reviewable changes.

## Target users

- Individual developers maintaining repositories with automated CI.
- Small engineering teams that want help triaging recurring build and test failures.
- Maintainers who need a traceable repair workflow rather than an opaque autonomous bot.

## Problem

CI failures require developers to inspect logs, identify the failing component, reproduce the problem, edit code, rerun checks, and prepare a change. This process can be repetitive and time-consuming.

## Product outcome

Cygnus should reduce the manual effort required to move from a CI failure to a validated, reviewable patch.

## Product boundaries

Cygnus is not:
- A replacement for code review.
- A guarantee that every CI failure can be repaired.
- An unrestricted shell agent.
- An auto-merge bot.
- A general-purpose software engineering agent in the initial product scope.

## Primary user journey

1. User configures a repository and provider credentials.
2. User runs a CLI command against a failed GitHub Actions run.
3. Cygnus fetches relevant metadata and logs.
4. Cygnus redacts sensitive content and diagnoses the failure.
5. Cygnus generates a patch with an explanation.
6. Cygnus validates patch scope and applies it to a temporary workspace.
7. Cygnus runs configured checks in a restricted sandbox.
8. Cygnus reports success or failure with evidence.
9. User reviews the proposed changes and explicitly approves PR creation.

## Product success signals

- Percentage of supported failures that produce a valid diagnosis.
- Percentage of generated patches that pass configured checks.
- False-positive repair rate.
- Time from failure selection to validated result.
- Number of unsafe or out-of-scope patch attempts blocked.
- LLM cost per completed run.
- Reproducibility and completeness of run reports.
