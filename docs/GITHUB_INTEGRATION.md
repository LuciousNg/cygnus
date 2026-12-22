# GitHub integration design

This document records the accepted M0 GitHub design. The initial integration targets GitHub.com. M2 uses read-only credentials and ends with a local diagnosis or a report of why diagnosis could not finish. M4 adds publication for eligible validated repairs under [ADR 0003](adr/0003-human-approved-pr.md).

## M2 and M4 scope

M2 requires a verified repository and a selected attempt that is completed with conclusion `failure`. Diagnosis additionally requires accessible, usable redacted evidence. M4 requires the latest attempt, an enrolled repository under the [sandbox profile](adr/0004-disposable-sandbox.md), a verified same-repository branch push, and the original branch still pointing to the failing SHA. M4 also requires a matching validated candidate and explicit publication approval.

| Situation | M2 read-only diagnosis | M4 publication |
|---|---|---|
| Same-repository push to a verified branch still at the failing SHA | Diagnose the pinned attempt. May read source at the exact failing SHA. | Eligible if the other M4 gates pass. The original branch is the only PR target. |
| Same-repository `pull_request` | Diagnose from selected attempt logs in the repository that owns the run. | Ineligible. The initial write path has no mapping from PR head or merge context to a repair target. |
| `pull_request` from a fork | Diagnose from accessible attempt logs in the repository that owns the run. The differing head repository is expected. Keep reads scoped to the run repository. | Ineligible. No fork checkout, fork writes or privileged validation. |
| Other event, tag push, or push whose branch origin cannot be proved | Diagnose from verified attempt logs. | Ineligible. The initial write path requires a verified branch push. |
| Original branch has advanced, changed SHA or disappeared | Diagnose the pinned historical attempt. If exact source is unavailable, use logs only and report the limitation. | Stop. The approved target ref must exist at the failing SHA. A different branch, reset or rebase is outside this flow. |
| Run was rerun | Diagnose the selected failed attempt if still readable. Keep job evidence pinned and label earlier attempts historical once a newer attempt is known. | Stop for a superseded attempt, even when the SHA is unchanged. The latest attempt can qualify independently once it fails and has fresh validation and approval. |
| Repository, run, attempt or SHA evidence does not match | Stop processing mismatched evidence and report the identity error. An expected fork head is allowed only in the logs-only path. | Stop. An identity mismatch invalidates eligibility and any approval. |
| Attempt is running, did not fail, or lacks usable logs | Report ineligibility or insufficient evidence. | Ineligible through this workflow. |

Rows for branch movement and reruns apply when the historical identity itself is intact. A live branch SHA different from the pinned CI SHA is a target change, while a source snapshot or job claiming a different SHA than the pinned attempt is an identity error. This proposal expands read-only diagnosis to PR and other event logs. It keeps M4 branch-push-only. Publishing from PRs or forks would require an owner decision on source and target mapping, trust, and credential scope.

Verify branch origin separately from the current target lookup. A bare `head_branch` plus a matching live branch SHA does not prove the original push was to a branch. Require authoritative full-ref evidence tied to the run, or qualify a controlled branch-only workflow whose exact run-bound definition at the failing SHA uses an explicit literal `on.push.branches` filter matching the branch and has no tag filters. If the definition cannot be tied to the run or branch origin is ambiguous, keep the report diagnosis-only. M4 must qualify this rule against a branch push, a same-named tag and a deleted branch. [Push event semantics](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#push) · [Branch and tag filters](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax#onpushbranchestagsbranches-ignoretags-ignore)

## Run, patch and ref identity

| Identity | Fields and rules |
|---|---|
| CI attempt | Run-owning repository numeric ID and canonical slug, workflow run ID, attempt number, event, workflow identity, head repository ID when provided, and full CI head SHA. Store the origin ref when proved. The selected attempt is immutable even if GitHub reruns the workflow. |
| Patch base | Exact commit SHA whose tree was used to generate, apply and validate the candidate. For this M4 path it equals the verified CI head SHA. It is bound to the candidate digest and independent of later target lookups. |
| PR base | Repository ID, full target branch ref and expected tip SHA displayed at approval. For the supported path the ref is the original branch and its expected tip equals the patch base. |
| PR head | Same repository, a repair branch ref reserved for this publication, and the SHA of the scoped commit. Derive the intended ref before approval. Record the head commit SHA after the approved local commit and before any push. On resume, include the recorded SHA if known. |

## Read-only evidence flow

1. Resolve the selected repository to its numeric ID and canonical slug, then read the workflow run in that repository. Default to the latest attempt at selection or accept an explicitly selected attempt number. Resolve that exact attempt and verify its identity and conclusion.
2. List failed jobs through the attempt-specific endpoint. Verify job membership and SHA against the pinned attempt and fetch only those jobs' bounded logs. Use the [data handling policy](DATA_HANDLING.md#screening-at-each-boundary) for log redirects, evidence screening and report storage.
3. If permitted source is needed, resolve the exact failing commit from the run-owning repository. Keep source reads pinned to the full SHA. Use logs only if exact source is unavailable and the evidence remains usable. Stop on contradictory identity. A rerun never substitutes evidence from another attempt.
4. Persist a local report tied to the selected attempt. M2 stops here. M3 may prepare and validate an eligible candidate without a publication commit or GitHub writes.

## GitHub permissions

| Operation | Fine-grained repository permission | Official documentation |
|---|---|---|
| Resolve repository identity | Metadata read | [Get a repository](https://docs.github.com/en/rest/repos/repos#get-a-repository) |
| Read current run, exact attempt, attempt jobs and job logs | Actions read | [Get a workflow run](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run) · [Get a workflow run attempt](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt) · [List jobs for an attempt](https://docs.github.com/en/rest/actions/workflow-jobs#list-jobs-for-a-workflow-run-attempt) · [Download job logs](https://docs.github.com/en/rest/actions/workflow-jobs#download-job-logs-for-a-workflow-run) |
| Verify an exact ref or commit and read source or workflow definition at the SHA | Contents read | [Get a reference](https://docs.github.com/en/rest/git/refs#get-a-reference) · [Get a commit](https://docs.github.com/en/rest/commits/commits#get-a-commit) · [Get repository content](https://docs.github.com/en/rest/repos/contents#get-repository-content) |
| Reconcile M4 PR state with read-only credentials | Pull requests read for list and get | [List pull requests](https://docs.github.com/en/rest/pulls/pulls#list-pull-requests) · [Get a pull request](https://docs.github.com/en/rest/pulls/pulls#get-a-pull-request) |
| Push one new repair branch by Git | Contents write | [GitHub App authentication for Git](https://docs.github.com/en/apps/creating-github-apps/authenticating-with-a-github-app/authenticating-as-a-github-app-installation) · [Git ref creation permission](https://docs.github.com/en/rest/git/refs#create-a-reference) |
| Create one PR | Pull requests write | [Create a pull request](https://docs.github.com/en/rest/pulls/pulls#create-a-pull-request) |

Use separate read and write credentials scoped to the selected repository. M2 does not need Pull requests read or any write permission. M4 reconciliation uses read credentials and may run without publication approval. Use a fine-grained PAT for local development or a repository-scoped GitHub App installation token for deployment. The publication credential is loaded or minted only after valid approval. Actions write, Workflows write and access to another repository are outside this path. GitHub repository rules still apply.

## Publication approval

Before asking for approval, show the repository, run URL and attempt, CI SHA and patch base SHA, exact candidate diff, changed paths and digest, target ref and expected SHA, intended repair ref, and the validation plan and outcome. Show the checks, image and profile, cleanup outcome, and durable validation result identifier. On resume show known branch/PR state and exactly which writes remain.

Bind explicit approval to the local run and publication operation, repository ID and canonical slug, workflow run and attempt, CI and patch base SHAs, target ref and expected SHA, intended repair ref, exact patch digest, and the validated plan and durable successful result, including their identities and policy/profile revision. A changed item, a newer attempt, or drift in known repair ref/commit state invalidates approval. A changed candidate, attempt or applicable policy requires fresh eligibility and validation before another approval. A moved or missing target makes this candidate ineligible, even if the user confirms again. Approval covers only the displayed operations in the current invocation. Another invocation must obtain explicit confirmation before any remaining write, even if the approved inputs are unchanged.

## Publication sequence

1. **Read and preview.** Check eligibility and any previous publication state using read credentials. Verify and show the exact retained candidate bound to the durable M3 result, and the remaining operations. A declined or missing approval ends the write path without loading write credentials or creating a scoped commit.
2. **Approved local commit.** After approval, rebuild from the patch base in an isolated workspace and verify the exact diff, actual manifest and full tree against the M3 result. Verify the created scoped commit has the approved base as sole parent and the validated tree. Record the commit and its SHA durably so resume can reuse that exact object. Leave the user's working tree and index untouched. [Reconstruction contract](PATCH_LIFECYCLE.md#m3-handoff-and-m4-reconstruction)
3. **Check before the first GitHub write.** Use read credentials to verify the repository, current and selected attempt, CI identity, target ref/SHA, repair ref state, and any existing PR. Recheck the approval and validation record against the candidate and commit. Screen the candidate and intended PR text under the [data handling policy](DATA_HANDLING.md#screening-at-each-boundary). For a new publication require an absent repair ref. For a resume require the expected state from reconciliation. Only then obtain the scoped write credential. Stop if permissions are known to be absent or the checks fail.
4. **Publish the repair branch.** Record intent, exact destination ref and commit SHA before the request. Push a single newly created repair ref with a condition that it did not already exist. Never overwrite a ref or change the PR base branch. Skip this write when reconciliation confirmed the matching repair ref and commit.
5. **Check before creating the PR.** Revalidate the repository, current attempt, target ref/SHA, confirmed repair ref/SHA, matching candidate/result, and approval. Check for an existing PR. If the target or attempt changed after the push, stop and report the branch as a partial outcome. Record PR creation intent before the request.
6. **Create and verify the PR.** Apply the [publication screening checks](DATA_HANDLING.md#screening-at-each-boundary), then create one PR from the approved repair branch to the approved target branch with screened diagnosis and validation context. Record the PR number and URL. Read back the PR head, base and current attempt. If drift is detected, report the existing PR and observed discrepancy and stop further writes. The PR API accepts branch names for head and base. These checks detect observed changes around the write and do not provide an atomic check-and-create guarantee for the two SHAs. [Create a pull request](https://docs.github.com/en/rest/pulls/pulls#create-a-pull-request)

The only remote writes are the new repair ref and the new PR. No automatic deletion, ref updates, force-push, PR edits, closes, merges, reruns or workflow changes.

## Partial and ambiguous outcomes

On timeout, interrupted write or inconclusive response, stop the write sequence and reconcile with read credentials. Compare the intended ref with its exact recorded SHA. Look up the known PR number or list by head and base, including closed PRs, then verify repository IDs, refs and SHAs. A match can establish an existing result. A conflicting or changed ref/PR, an unavailable read, or uncertain absence blocks a write. Do not infer a failed write from a missing response or from a lookup that could not establish absence.

- **Matching branch, PR definitively absent.** Record a partial outcome. After a new confirmation and all rechecks, use the existing branch for PR creation.
- **Both writes definitively absent and neither was previously confirmed.** A subsequent eligible invocation may proceed only after explicit confirmation. It uses the recorded commit if the approved inputs are still current. A previously confirmed ref or PR that disappears is drift and requires human review.
- **Matching PR found.** Return its identity and current status without writes. A closed PR stays closed. For head/base or attempt drift, report the observed PR with the discrepancy for human review.
- **Target or attempt stale after push.** Report the branch and any observed PR. No automatic cleanup or retargeting. Fresh approval alone cannot make the stale candidate eligible.

## M2 and M4 acceptance scenarios

| Scenario | Required evidence |
|---|---|
| M2 matrix cases, including fork, stale branch and rerun | Correct report or typed stop for each row. Attempt-specific job and log access, no cross-repository or cross-attempt substitution, and no loaded write credential or remote mutation. |
| Approval missing, declined or from a previous invocation | No scoped commit, write credential access, branch push or PR creation. Read-only reconciliation remains available. |
| Target SHA changes or disappears, attempt changes at the same SHA, or CI identity mismatches | Block the first write when observed in its precheck. If observed after push, block PR creation and record the branch. If first observed after PR creation, report the PR with drift and perform no follow-up write. |
| Patch digest, scoped commit tree, plan or validation result differs | Block publication. Require an eligible validated candidate and new approval before further writes. |
| Insufficient read or write permission, or GitHub denies a write | Fail closed with an actionable report. A denied PR write after a confirmed branch push leaves the branch as a partial result. Do not escalate credentials or substitute another target. |
| Push times out, but the branch exists at the exact SHA | Read-only reconciliation records the branch. A subsequent confirmed invocation skips the push and rechecks eligibility before the PR write. |
| PR response is lost, or lookup returns a conflict or uncertain state | Reconcile an exact matching PR without duplicating it. Block writes on conflicting or unverified state. |
| Successful eligible same-repository branch push | Show exact preview, confirm scope, create one scoped commit, one repair ref and one PR, and verify the user's existing working tree and index remain untouched. |
