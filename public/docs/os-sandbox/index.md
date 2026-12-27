> Canonical HTML: https://pwnterm.sh/docs/os-sandbox/ | Full index: https://pwnterm.sh/llms.txt

# OS Kernel Sandbox: macOS Seatbelt & Linux bubblewrap

Cryptographic signatures prove *who built* a plugin binary, not that it is free of memory corruption, RCEs, or credential snooping. PwnTerm enforces **mandatory default-deny OS kernel sandboxing** (`internal/sandbox`) for every third-party `entrypoint.type = "binary"` plugin as well as scripted `request_mutator` transforms (`sandbox_js` / `sandbox_python`).

## Platform Sandbox Backends

| OS | Kernel Mechanism | Invoked Runner | If Backend Missing / Restricted |
| --- | --- | --- | --- |
| **macOS** | Apple Seatbelt (`sandbox(7)` SBPL) | `/usr/bin/sandbox-exec -p <profile> -- <bin>` | **Fail-closed** (refuses launch) |
| **Linux** | User, Mount, PID & Net Namespaces | `bwrap` (`bubblewrap`) | Probes `bwrap` + userns at preflight; **fails closed** on error |
| **Windows / Other** | None | *(none)* | **Fail-closed** (`builtin`, `playbook`, `report`, `http-mcp` still work) |

## Default-Deny Policy Invariants (`LaunchModeSandboxedBinary`)

Binary entrypoints never spawn via raw `exec.Command`. Before launch, PwnTerm canonicalizes all paths (`filepath.EvalSymlinks`) to block symlink escapes and scrubs the environment down to locale defaults, isolated `HOME`/`TMPDIR`, and manifest-declared `permissions.secrets` (`env:VAR`).

- **Allowed by Kernel**:
  - Read-only access to the immutable plugin package directory (`~/.pwnterm/plugins/packages/<id>/<version>/`) and minimal OS shared libraries (`/usr/lib`, `/System/Library`, `/lib*`, `/etc/ssl/certs`).
  - Read/write access **only** to the isolated `0700` per-plugin scratch/data directory.
  - Inherited stdio IPC pipe back to PwnTerm's MCP or `pwnterm-c2/1` broker.
  - Outbound network **only** when `permissions.network` is non-empty and host egress is unlocked.
- **Denied by Kernel (`EPERM` / `EACCES` / `ENETUNREACH`)**:
  - Reading or writing `~/.pwnterm` (`config.json`, `platform.db`, `plugin-lock.json`, `plugin-keys/`, `plugin-env/`), `~/.ssh`, `~/.aws`, `~/.kube`, browser profiles, or workspace repositories (unmounted on Linux tmpfs root; explicitly denied in macOS SBPL).
  - Forking or exec'ing arbitrary child shells/binaries (`process-fork` and child `process-exec*` denied on macOS Seatbelt).
  - Opening any network socket when `permissions.network` is empty (`--unshare-net` loopback-only namespace on Linux; `deny network*` on macOS, or port-filtered `network-outbound` when declared).

## Proxy Kill-Switch Interaction & Linux `bubblewrap` Tip

- **Fail-Closed Proxy Cooperation**: Whenever the global `/proxy` kill-switch is locked, a session proxy is pinned, or the task binds a named `ProxyProfile`, **network-enabled sandboxed binaries are refused at preflight** so a raw binary cannot dial direct TCP around your proxy. Offline sandboxed binaries (`permissions.network` empty) continue to run safely.
- **Ubuntu 23.10+ AppArmor Userns**: If `pwnterm plugin doctor <id>` reports an unprivileged user-namespace denial on Ubuntu 23.10/24.04+, install the distro `bubblewrap` package (`apt install bubblewrap`), which ships `/etc/apparmor.d/bwrap` without weakening kernel-wide sysctls.
