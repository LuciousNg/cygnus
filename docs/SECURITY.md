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

The initial profile is proposed in [ADR 0004](adr/0004-disposable-sandbox.md). Only explicitly enrolled, operator-controlled repositories with offline checks are eligible. Use a dedicated disposable Ubuntu Server 24.04 LTS amd64 VM on a trusted Linux KVM/libvirt host, with a qualified Docker Engine/`runc` stack, cgroup v2, built-in seccomp and enforcing Docker AppArmor.

- **Identity and privileges.** Require an explicit nonzero UID and GID for every workload process. Drop all Linux capabilities and disable privilege escalation. Disallow privileged mode, shared host namespaces and extra devices. Keep the guest's local rootful daemon and its API on the trusted worker side. [Docker run security options](https://docs.docker.com/reference/cli/docker/container/run/#security-opt) · [Docker seccomp](https://docs.docker.com/engine/security/seccomp/) · [Docker AppArmor](https://docs.docker.com/engine/security/apparmor/)
- **Command authorization.** Read the image and exact command plan from operator-approved configuration outside the target checkout. Each command is a nonempty argv list beginning with an absolute executable path in the vetted image. Execute it directly with a fixed working directory and literal arguments. Reject strings, shell wrappers, interpolation and implicit image entrypoints. Logs, CI definitions, repository files and model responses cannot supply the plan. The approved tools may execute repository code inside the sandbox.
- **Network.** Require Docker's `none` mode with container loopback only, no port publishing and no additional networks. The profile has no network opt-in. Preload the image and dependencies. Keep the VM off production and developer networks, with only an operator-controlled provisioning and result channel outside the container. [Docker none driver](https://docs.docker.com/engine/network/drivers/none/)
- **Filesystem and image.** Require a preloaded, operator-vetted image pinned by digest. Mount a fresh snapshot of the verified base and checked patch read-only from a dedicated guest staging directory. Keep the image root filesystem read-only. Restrict writes to explicitly sized scratch mounts and bounded runtime-managed areas such as shared memory. Exclude shared host folders, the user's working tree, Git metadata, host home and persistent volumes. Reject unexpected mounts and snapshots with out-of-scope paths or unsupported file types. [Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/) · [Docker tmpfs mounts](https://docs.docker.com/engine/storage/tmpfs/)
- **Credentials and Docker socket.** Screen the image and snapshot for sensitive data. Allow only explicitly approved, non-secret environment values. Exclude inherited environment, tokens, SSH agent sockets, Git credential helpers, Docker sockets and remote daemon endpoints. GitHub and model credentials stay on the coordinator side.
- **Resource ceilings.** Enforce 2 CPUs, 2 GiB memory with no additional swap, 128 PIDs and a 600-second monotonic deadline for the whole attempt as proposed starting limits. Cap staged input at 128 MiB and 10,000 entries, aggregate writable scratch including shared memory at 256 MiB, and combined stdout/stderr capture at 256 KiB per attempt. Bound VM staging and daemon backing disk and prevent unbounded daemon-side log spooling. M3 qualifies the values and records the effective guest disk ceiling. [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/) · [Docker logging drivers](https://docs.docker.com/engine/logging/configure/)
- **Cleanup.** Track run-owned resources outside the workload. After success, failure, timeout or cancellation, stop the container and its processes, remove run-owned resources and verify their absence. Reconcile interrupted cleanup using recorded identities. When verification fails, record a safe cleanup error, quarantine the VM and have the operator discard it from outside the guest. Discard the disposable VM at run end.

#### Refusal and publication gates

Before running repository code, confirm enrollment, base and patch identity, snapshot scope, approved plan and image, host qualification and effective sandbox configuration. Refuse validation if a required control is missing, unverifiable or inconsistent with the approved profile. Stop on a deadline, detected resource exhaustion, policy violation, cancellation, runtime loss or unavailable trustworthy result. An ordinary nonzero check exit can enter the existing bounded repair loop only with usable evidence and confirmed cleanup.

Require every authorized check to pass under verified controls and require a durable result tied to the exact candidate, base, image, plan and profile revision. Before marking the result eligible for publication, confirm attempt cleanup and VM disposal from outside the guest. A refused, stopped or ambiguous run, or uncertain cleanup, blocks publication even if a command reported success. In M4 the normal explicit approval and target recheck still apply. Rebuild the publication candidate from its verified base and checked patch.

#### Sample configuration follow-up

[The current sample](../.cygnus.example.yml) is scaffolding. Synchronize it in M3 alongside sandbox enforcement.

| Current sample | Required M3 update |
|---|---|
| Header suggests copying beside the checkout | Document the trusted config location outside the target checkout for validation plans. |
| `validation.commands` contains scalar `pytest` | Use a list of argv lists with an absolute executable path matching the vetted image. Reject scalar commands and document direct execution. |
| `runtime: docker` | Document the supported VM/Engine profile and require a preloaded image digest. Nonzero UID/GID, confinement, filesystem and credential rules are mandatory profile requirements. |
| `network_enabled: false` | Document the fixed offline policy and reject `true` for this profile. |
| `timeout_seconds: 600`, `memory_limit: "2g"`, `cpus: 2` | State per-attempt units and scope. Document swap, PID, input, scratch, guest disk, output and cleanup controls, including which are fixed by policy. |

### GitHub writes
- Keep M2 read-only. M4 requires a verified latest failed attempt of a same-repository branch push, with the original target ref still at the verified patch base SHA.
- Keep read and write credentials separate and scoped to the selected repository. Obtain the write credential only after valid approval and publication checks.
- Require explicit approval before the scoped publication commit, repair branch push or PR creation. Recheck before the first remote write and before PR creation. Reconcile uncertain results read-only and require new confirmation for further writes in a later invocation. [GitHub publication policy](GITHUB_INTEGRATION.md#publication-sequence)
- Never automatically merge in the initial product scope.

## Proposed patch and validation contract

1. Bind each unified diff to the verified base SHA and diagnosis. Bound diff bytes, file count and changed lines. Initially support regular text-file edits, additions and deletions inside explicitly approved paths. Reject binary patches, renames, mode changes, symlinks, submodules and changes to workflow or Cygnus policy files.
2. Check every old and new patch path, including parent directories for new files. Reject ambiguous paths, paths outside the allowed scope, and paths that resolve outside the disposable root. Apply using Git's patch check and verify the resulting change manifest against the checked paths and permitted file types.
3. Validate the checked patch under the [sandbox policy](#sandbox). Return command exit codes or a typed refusal, timeout, resource, startup, cleanup or cancellation outcome. Screen bounded output before persistence or reuse.

## M3 verification matrix

### Verified through documentation

Ubuntu documents KVM/libvirt VM management. Docker documents the Ubuntu Engine target, cgroup-related limits, the loopback-only `none` driver, read-only mounts and sized tmpfs, and seccomp and Docker AppArmor. These references establish available mechanisms. The exact host and runtime combination, effective enforcement, coordinator gates and failure recovery require M3 tests. [Ubuntu VM management](https://ubuntu.com/server/docs/how-to/virtualisation/libvirt/) · [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/) · [Sandbox controls and references](#sandbox)

### Runtime evidence required

Use controlled fixtures on the qualified VM. Record exact versions, effective policies, sanitized observations, cleanup status and gate decisions. Exercise a passing offline check and the refusal and failure paths below. M3 verifies the publication eligibility record without writing to GitHub.

| Required control | Evidence to collect in M3 | Refuse, stop or block when |
|---|---|---|
| Host, runtime and repository | Record hypervisor and guest versions, guest isolation and lifecycle, local daemon identity, cgroup version and controllers. Exercise a mismatched host and an unenrolled repository. | Host/runtime qualification, dedicated VM, trusted handoff or enrollment is missing or unverifiable. Refuse. |
| Base, snapshot and image | Record verified SHA, checked patch digest, staged manifest and the resolved preloaded image digest. Exercise a stale base, out-of-scope snapshot and unavailable or mismatched image. | Identity, scope, provenance or local image availability fails. Refuse without pulling or building an image. |
| Command source and argv | Verify the fixed working directory and literal argument boundaries using spaces and punctuation. Exercise rejection of scalar commands, shell wrappers, unexpected entrypoints and repository-supplied plans. | Plan source, argv, executable or launch semantics deviate from policy. Refuse. |
| Non-root identity | Compare resolved container identity with observed launcher and child UID/GID. Exercise implicit or zero IDs. | An ID is zero, implicit or unverifiable. Refuse or stop. |
| Privilege and namespace confinement | Compare effective capabilities, privilege-escalation flag, seccomp/AppArmor state, namespace sharing and devices with the profile. Exercise a weakened policy. | A privilege, device, namespace or confinement requirement fails or is unknown. Refuse or stop. |
| Network | Record effective network mode and port mappings. Observe loopback only and confirm absence of access to an isolated lab endpoint. Exercise a network-enabled plan. | A network exception, port or extra network is present, or isolation is unverifiable. Refuse or stop. |
| Filesystem and disk | Inspect mount inventory. Verify read-only root and snapshot, bounded scratch, input byte and entry limits, guest disk ceiling and preservation of the original working tree. | An unexpected mount or writable path is present, input exceeds policy, or a storage ceiling is absent. Refuse. Stop on exhaustion. |
| Credentials and daemon isolation | Inspect allowed environment keys and mounts. Use inert markers to verify exclusion of secrets, host home, Git metadata, sockets and daemon endpoints. | Screening, credential or daemon isolation fails or is unknown. Refuse or stop. |
| CPU, memory, swap and PIDs | Record effective cgroup settings. Demonstrate CPU throttling and enforcement of memory, swap and PID limits. Exercise a missing controller. | A ceiling is unenforceable or differs from policy. Refuse. Stop on detected memory or PID exhaustion. |
| Deadline and output | Collect timings and typed outcomes for deadline and output-cap fixtures. Verify whole-attempt timing, output screening and bounded daemon-side storage. | Timer or capture controls are unavailable. Refuse. Stop on timeout, output cap or result collection failure. |
| Cleanup and interruption | Record resource inventory after success, nonzero exit, timeout, cancellation and coordinator or runtime loss. Verify reconciliation and hypervisor-side confirmation of VM disposal. | Cleanup or VM disposal status is uncertain. Keep the result ineligible, quarantine the VM if still present and block publication. |
| Publication eligibility | Verify exact candidate success, completed checks, confirmed cleanup and durable matching result are all required. Exercise policy drift, record failure and cleanup uncertainty after exit zero. | Outcome or identity is incomplete, unmatched or uncertain. Block publication. |

## Security acceptance checks

- A secret in a fixture log is redacted before model input.
- A patch attempting path traversal is rejected.
- A patch cannot modify files outside its workspace.
- Sandbox timeout and resource limits are enforced.
- Sandbox has no Docker socket, no external network and no network opt-in.
- Existing user changes are not staged or overwritten.
- A mismatched CI or patch identity is rejected. A moved or missing target or superseded attempt blocks publication, while verified historical logs remain eligible for read-only diagnosis.
- GitHub write actions require an approved user action.
