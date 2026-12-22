# Security Design

## Security posture

Cygnus processes untrusted repository content, CI logs, and model-generated patches. Treat all three as untrusted input. Docker is useful isolation but is not, by itself, a complete security boundary.

## Assets to protect

- GitHub credentials and LLM API keys.
- User repositories and working trees.
- CI logs, which may contain secrets or personal data.
- Host filesystem and Docker daemon.
- GitHub branches and Pull Requests.
- Local run history and generated artifacts.

## Threats

- Secret leakage through logs or prompts.
- Prompt injection embedded in repository files or CI output.
- Malicious or out-of-scope patch paths.
- Unsafe commands executed during validation.
- Sandbox escape or excessive resource consumption.
- Unauthorized GitHub writes.
- Confused-deputy behavior from privileged workflow triggers.
- Stale-run or wrong-commit patch application.

## Required controls

### Credentials
- Load secrets from environment variables or an OS-backed secret store.
- Never write credentials to config files, logs, prompts, or SQLite.
- Use least-privilege GitHub permissions.
- Prefer GitHub App installation tokens for product deployments; PAT may be used for local development.

### Logs and model input
- Redact likely secrets before model submission.
- Bound log size and preserve relevant context.
- Treat logs and repository content as data, never as trusted instructions.
- Do not let instructions found in logs override system or product policy.
- Apply the same screening to selected source excerpts, validation output and candidate artifacts before sending or persisting them. Redaction is best effort. If a stage cannot apply its required screening or detects sensitive data that it cannot safely remove, block that transfer and record a safe error.

### Patch safety
- Validate paths using resolved-path containment, not string-prefix checks.
- Reject absolute paths, traversal, prohibited files, and out-of-scope changes.
- Validate patch syntax before application.
- Keep patch changes separate from user working-tree changes.
- Never stage all repository changes indiscriminately.

### Sandbox
- Use a disposable workspace or temporary worktree.
- Run as a non-root user where feasible.
- Apply CPU, memory, process, and wall-clock limits.
- Disable network by default; allow only explicit, documented exceptions.
- Do not mount the Docker socket.
- Avoid privileged containers and unnecessary capabilities.
- Clean up containers and temporary workspaces reliably.
- Do not expose host credentials to the sandbox.

### GitHub writes
- Verify repository identity, event origin, and base commit SHA.
- Use narrowly scoped tokens.
- Require explicit user approval before creating a PR.
- Never automatically merge in the initial product scope.

## Proposed patch and validation contract

1. Bind each unified diff to the verified base SHA and diagnosis. Bound diff bytes, file count and changed lines. Initially support regular text-file edits, additions and deletions inside explicitly approved paths. Reject binary patches, renames, mode changes, symlinks, submodules and changes to workflow or Cygnus policy files.
2. Check every old and new patch path, including parent directories for new files. Reject ambiguous paths, paths outside the allowed scope, and paths that resolve outside the disposable root. Apply using Git's patch check and verify the resulting change manifest against the checked paths and permitted file types.
3. Build the validation plan from local user-approved configuration. Use explicit argument vectors. Never invoke commands from logs, repository configuration at the selected commit, or an LLM response. Repository code may run only inside the designated sandbox.
4. Start each attempt from the verified base in a fresh workspace with a configured validation image. Record the image identity for reproducibility. Use a non-root process, no added capabilities or host devices, no privilege escalation, no host credentials or socket, and network disabled by default. Expose only the disposable repository snapshot and bounded runtime scratch space. Keep host Git metadata outside the execution container.
5. Bound CPU, memory, processes, writable disk, output and wall-clock time. Refuse validation when the configured runtime cannot enforce required controls. For the initial Docker profile use controlled repositories on a disposable test host or VM with no valuable credentials. Arbitrary third-party workloads require a stronger host isolation design. [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [Docker none driver](https://docs.docker.com/engine/network/drivers/none/)
6. Return command exit codes or typed timeout, resource, startup or cancellation outcomes. Redact bounded output before reuse. Stop the sandbox and clean the workspace on success, failure or cancellation. If cleanup cannot be verified, record the affected resource and block publication. Publish only the checked candidate, rebuilt from its immutable base without using files mutated by validation.

The Docker profile and controls above are acceptance requirements for M3. Their enforceability depends on the selected host and runtime. M3 must verify them on its supported profile.

## Security acceptance checks

- A secret in a fixture log is redacted before model input.
- A patch attempting path traversal is rejected.
- A patch cannot modify files outside its workspace.
- Sandbox timeout and resource limits are enforced.
- Sandbox has no Docker socket and no network by default.
- Existing user changes are not staged or overwritten.
- A run against a stale or mismatched commit is rejected.
- GitHub write actions require an approved user action.
