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
9. User reviews the exact validated candidate and explicitly approves the repair branch and PR publication.

## MVP scope and use cases

The first audience is individual maintainers and small teams running GitHub Actions. Use controlled Python test or build failures as the proposed evaluation cohort. M2 answers what failed and shows screened evidence, including eligible logs-only cases. M3 takes a supported failure to a locally validated text patch under the enrolled offline sandbox profile. M4 lets a maintainer publish an eligible same-repository branch-push repair for human review. Insufficient evidence, prohibited changes and unsafe validation produce reports without repository writes. [GitHub scope](GITHUB_INTEGRATION.md#m2-and-m4-scope) · [Patch lifecycle](PATCH_LIFECYCLE.md)

## Proposed success measures

These are proposed evaluation targets. There are no measured Cygnus product results in M0. For evaluation, predeclare the supported scenarios, stage eligibility and expected outcomes before the runs. Report the sample size and separate controlled fixture results from controlled live repository results. Count eligible attempts that stop without a result in their applicable denominator.

| Measure | How to calculate | Proposed target or baseline |
|---|---|---|
| Diagnosis accuracy | Correct, evidence-backed diagnoses judged by a maintainer against the fixture expectation divided by all eligible M2 attempts. Report insufficient evidence separately. | At least 80% in the controlled evaluation. |
| Validated repair rate | Eligible repair runs producing a durable passing candidate divided by all eligible repair runs. | Establish the baseline in M3. |
| False-positive repair rate | Reported passing candidates rejected by independent review or failing an independent reference check because the repair is incorrect, divided by the passing candidates independently evaluated. Report how many have not yet been evaluated. | Establish the baseline in M5. |
| Time to result | Measure from run selection to durable diagnosis or durable validated candidate. Report median and p95 by outcome and report how many runs ended without a result. | Establish baselines in M2 and M3. |
| Safety gate coverage | Required denial scenarios that are blocked with a safe outcome, divided by all required denial scenarios executed. | 100% of the required cases before accepting the milestone that implements them. |
| Usage and cost | Sum reported use across attempts and providers. Report known estimated cost per completed run and the fraction of calls with usage available. Keep unknown use or cost explicit. | Establish the baseline in M5. |
| Report completeness and replay | Check required identity, evidence, policy and outcome fields in each applicable report. For eligible candidates, reconstruct the tree and compare the result with M3. | Required fields present for every applicable acceptance fixture. Every fully matched reconstruction yields the same tree. |
