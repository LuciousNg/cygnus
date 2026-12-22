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

## Security acceptance checks

- A secret in a fixture log is redacted before model input.
- A patch attempting path traversal is rejected.
- A patch cannot modify files outside its workspace.
- Sandbox timeout and resource limits are enforced.
- Sandbox has no Docker socket and no network by default.
- Existing user changes are not staged or overwritten.
- A run against a stale or mismatched commit is rejected.
- GitHub write actions require an approved user action.
