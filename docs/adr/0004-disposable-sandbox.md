# ADR 0004: Use disposable restricted workspaces for validation

- Status: Proposed
- Date: 2026-12-22

## Context
Validation commands execute repository-controlled code and may be malicious or destructive. The user's working tree must remain untouched.

## Proposed decision

Use one dedicated, disposable **Ubuntu Server 24.04 LTS amd64 VM per repair run**. The reference host is a patched, operator-controlled Linux hypervisor running KVM/libvirt. The execution host is the Ubuntu guest. Use Docker Engine with the standard OCI runtime (`runc`), cgroup v2, built-in Docker seccomp and enforcing Docker AppArmor. The rootful daemon is local to the guest and accessible only to the trusted worker. Every workload process runs with an explicit nonzero UID and GID. M3 qualifies and records the actual guest kernel, Engine, runtime and hypervisor versions. [Ubuntu virtualization](https://ubuntu.com/server/docs/how-to/virtualisation/libvirt/) · [Docker Engine on Ubuntu](https://docs.docker.com/engine/install/ubuntu/)

Support repositories controlled by the operator or team, enrolled explicitly for offline validation, with a verified base and preinstalled build or test dependencies. Repository content and generated patches remain untrusted. Third-party repositories, fork workloads, shared runners, Windows or macOS execution hosts, and workloads requiring network, privileged execution, host devices or secrets are outside the initial profile.

The VM has no shared host folders, forwarded sockets or production credentials. Pass a bounded verified snapshot and the locally approved plan to the trusted worker. Return bounded, screened results. GitHub and model credentials stay on the coordinator side. Each repair attempt gets a fresh container and snapshot from the verified base plus checked patch. Pin an operator-vetted, preloaded image by digest. Only commands from the operator-approved configuration outside the target checkout are authorized. Each command is an argv list beginning with an absolute executable path in the vetted image, with a fixed working directory and literal arguments. Invoke it directly without a shell wrapper, string splitting or interpolation. [Controls and refusal policy](../SECURITY.md#sandbox)

## Alternatives reviewed

| Host and runtime | Benefit and trade-off | Disposition |
|---|---|---|
| Rootful Docker Engine directly on a Linux workstation or shared runner | Familiar lifecycle, with the daemon and workload sharing the host's trust boundary. The daemon has powerful host access and the containers share the host kernel. [Docker Engine security](https://docs.docker.com/engine/security/) | Excluded from the initial profile. |
| Rootless Docker Engine in a dedicated Linux VM | Runs the daemon without root. CPU, memory and PID enforcement requires cgroup v2 and systemd with the required controllers available. This adds a platform qualification path. [Docker rootless mode](https://docs.docker.com/engine/security/rootless/) · [Rootless resource limits](https://docs.docker.com/engine/security/rootless/tips/#limiting-resources) | Revisit after M3 qualifies the reference profile. |
| Docker Desktop with WSL 2 on Windows | Convenient for local development. Docker documents the shared WSL 2 kernel and integration with user distributions, which would require a separate isolation and filesystem review. [Docker Desktop WSL 2 backend](https://docs.docker.com/desktop/features/wsl/) | Excluded from the initial profile. |
| Docker with gVisor (`runsc`) | Adds a userspace kernel between the workload and host kernel. Adds a runtime and requires workload compatibility qualification. [gVisor architecture](https://gvisor.dev/docs/) · [gVisor compatibility](https://gvisor.dev/docs/user_guide/compatibility/) | Revisit if the threat model expands. |

## Consequences

The disposable guest adds a boundary around the Docker daemon and gives the operator an independent way to contain an interrupted run. The design retains the planned Docker integration and limits M3 qualification to one host profile. It requires VM provisioning, offline images and a trusted worker. It assumes a trusted hypervisor, worker and image supply. The profile is intended for controlled repositories only.

Refuse validation if enrollment, provenance, plan, host qualification or any required control cannot be established. Stop a running attempt on a sandbox violation or failure. Block publication unless the exact candidate passed all checks under verified controls, attempt cleanup and VM disposal were confirmed, and the result was durably recorded. The [M3 verification matrix](../SECURITY.md#m3-verification-matrix) defines the evidence required.
