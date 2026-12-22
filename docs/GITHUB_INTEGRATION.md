# GitHub integration design

Proposed for M0 review. M2 implements read-only diagnosis. M4 adds publication.

## Select and verify a run

1. Accept a repository slug and workflow run ID. Resolve the repository via GitHub and record its numeric ID and canonical slug. Restrict the initial integration to GitHub.com.
2. Read the run under that repository and require a completed failure. Record the run attempt, event, head repository ID, branch and full commit SHA. For the initial supported repair path, require a same-repository `push` to a branch and verify its head is still the failed SHA. Other event types and fork heads are outside the initial repair scope.
3. List failed jobs for the selected attempt and retrieve bounded logs for those jobs. Tie each excerpt to its job and attempt. If logs are unavailable or no usable evidence survives redaction, return an explicit outcome. The workflow and job APIs permit read-only access with repository Actions read permission. [Workflow runs](https://docs.github.com/en/rest/actions/workflow-runs) · [Workflow jobs](https://docs.github.com/en/rest/actions/workflow-jobs)
4. Log downloads use short-lived redirects. Follow permitted HTTPS targets without forwarding the GitHub API credential or recording the signed URL. Bound redirect count, response size and download time. Redact raw data before sending it to a model or persisting evidence. [Job log download](https://docs.github.com/en/rest/actions/workflow-jobs#download-job-logs-for-a-workflow-run-job)
5. When source is needed, obtain the exact commit into an isolated local snapshot. Never substitute the caller's current working tree or a branch whose head has moved. A rerun after selection requires resolving a new attempt.

## Permission model

| Operation | Fine-grained repository permission | When available |
|---|---|---|
| Identify repository | Metadata read | During selection |
| Read run, attempt, jobs and logs | Actions read | During diagnosis |
| Read branch SHA and source commit | Contents read | During diagnosis and validation |
| Publish a new repair branch | Contents write | After explicit approval |
| Create and reconcile a PR | Pull requests write | After explicit approval |

Use credentials limited to the selected repository. Suggested local setup is a fine-grained PAT. Prefer a repository-scoped GitHub App installation token for deployments. Load the publication credential only in the approved publication use case. The initial scope requires no Actions or Workflows write permission. [Git references](https://docs.github.com/en/rest/git/refs) · [Create a pull request](https://docs.github.com/en/rest/pulls/pulls#create-a-pull-request)

## Approval and publication

1. Present the repository, target branch and SHA, exact diff, changed paths and validation outcome. Bind explicit approval to the local run, verified repository and workflow attempt, target branch and SHA, candidate digest, and validation plan. No unattended approval in the initial CLI.
2. Re-read repository identity, attempt and target head before the first remote write. If the target advanced, the attempt changed, or the candidate or policy no longer matches, block publication and require a new validated result and approval. Branch heads can move after this check. Recheck before PR creation and surface concurrent changes detected after submission.
3. Rebuild the approved change on the verified SHA in a separate local workspace. Verify its change manifest and create a scoped commit. Publish to a uniquely derived repair branch. Never force-push or update a target branch directly.
4. Persist the intended operation before writing. On a timeout or interrupted write, look up the intended head ref and commit, and find any PR matching the approved head and base before retrying. Reuse a matching result. Treat a conflicting commit or PR as a failure. Report a confirmed branch with no PR as a partial outcome. Reconfirm approval before another invocation performs writes.
5. Create a PR with a concise diagnosis, bounded validation summary and link or identifiers for the failed run. Omit credentials, signed URLs and raw logs. Record PR identity and URL. Publication ends with the PR available for human review.
