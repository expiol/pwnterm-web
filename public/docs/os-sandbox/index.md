> Canonical HTML: https://pwnterm.sh/docs/os-sandbox/ | Full index: https://pwnterm.sh/llms.txt

# OS Kernel Sandbox: macOS Seatbelt & Linux bubblewrap

When you install a third-party `stdio-mcp` or `c2-adapter` plugin whose entrypoint is a compiled executable (`entrypoint.type = "binary"`), cryptographic signature verification proves *who built the binary*, not *that the binary is free of bugs, RCEs, or curious file reads*. Without OS-level confinement, a compromised or buggy plugin binary could read `~/.ssh/id_ed25519`, exfiltrate `~/.pwnterm/config.json`, spawn background shells, or dial direct TCP connections around your pinned SOCKS5 proxy.

Starting in `v3.4` (`internal/sandbox` + `internal/plugin/sandboxexec.go`), PwnTerm enforces **mandatory default-deny OS kernel sandboxing** for every `entrypoint.type = "binary"` plugin.

## Structural Enforcement (`LaunchModeSandboxedBinary`)

Binary plugins can **never** be spawned via raw `exec.Command(binaryPath)`:

- Both the read-only MCP stdio launcher (`mcplauncher`) and the C2 `ProcessRunner` construct execution exclusively through `SandboxArgv` (`LaunchModeSandboxedBinary`).
- Before spawning, PwnTerm resolves canonical real paths (`filepath.EvalSymlinks`) for the package directory, entrypoint executable, and private work directory—rejecting any symlink escape outside `~/.pwnterm/plugins/packages/<id>/<version>/`.
- A sanitized, minimal environment is constructed: only safe locale/runtime defaults plus explicitly declared `permissions.secrets` (`env:VAR`) are passed; `HOME` and `TMPDIR` point to an isolated private directory; reserved PwnTerm control variables and `${ENV}` proxy secrets are stripped.

## Platform Sandbox Backends

| Operating System | Kernel Mechanism | Binary Invoked | Behavior When Backend Missing / Unsupported |
| --- | --- | --- | --- |
| **macOS** | Apple Seatbelt (`sandbox(7)` SBPL) | `/usr/bin/sandbox-exec -p <profile> -- <bin>` | **Fail-closed** (refuses to launch binary). |
| **Linux** | User, Mount, PID & Network Namespaces | `bwrap` (`bubblewrap`) | Probes `bwrap` + unprivileged userns at preflight; **fails closed** if unavailable or restricted by AppArmor/sysctl. |
| **Windows / Other** | No equivalent unprivileged kernel profile | *(none)* | **Fail-closed** (`entrypoint.type=binary` plugins are refused; `builtin`, `playbook`, `report`, and `http-mcp` still work). |

## What the Default-Deny Sandbox Policy Enforces

```text
┌───────────────────────────────────────────────────────────────────────────┐
│                Sandboxed Plugin Process (entrypoint.type=binary)          │
│                                                                           │
│  ALLOWED:                                                                 │
│   ✓ Read immutable plugin package dir (plugins/packages/<id>/<version>/)  │
│   ✓ Read minimal OS system libraries (/usr/lib, /System/Library, /lib*)   │
│   ✓ Read/Write ONLY private plugin work/data dir (0700 isolated scratch)  │
│   ✓ Communicate with PwnTerm broker over inherited stdio pipes            │
│   ✓ Network ONLY if `permissions.network` is non-empty AND host egress    │
│     is unlocked (macOS filters exact TCP/UDP ports; Linux unshares net    │
│     completely when `permissions.network` is empty)                       │
│                                                                           │
│  DENIED BY KERNEL (EPERM / EACCES / ENETUNREACH):                         │
│   ✗ Reading ~/.pwnterm (config.json, platform.db, plugin-lock, keys)      │
│   ✗ Reading ~/.ssh, ~/.aws, ~/.kube, browser profiles, or user Documents  │
│   ✗ Writing anywhere outside the private per-plugin scratch/data dir      │
│   ✗ Forking / exec'ing arbitrary child binaries (Seatbelt process-fork /  │
│     process-exec* denied outside entrypoint)                              │
│   ✗ Opening any socket when `permissions.network` is omitted/empty        │
└───────────────────────────────────────────────────────────────────────────┘
```

### macOS Seatbelt (`internal/sandbox/seatbelt.go`)

On macOS, PwnTerm compiles a minimal Scheme-based Seatbelt Profile Language (SBPL) policy per invocation:

- Starts from `(version 1) (deny default)`.
- Grants `file-read*` strictly to required system dynamic-linker paths (`/usr/lib`, `/System/Library`, `/Library/Preferences`, `/dev/null`, `/dev/urandom`) and the canonicalized read-only plugin package directory.
- Explicitly denies access to the operator's home directory, `~/.pwnterm`, `~/.ssh`, Keychain databases, and temporary IPC sockets, carving out `file-read*` / `file-write*` **only** for the plugin's dedicated private work directory (and `pluginData` directory when `permissions.pluginData: true`).
- Denies `process-fork` and child `process-exec*` (beyond the initial target binary) so a binary adapter cannot shell out to `/bin/sh` or `curl`.
- Denies `network*` completely unless `permissions.network` declares specific `host:port` entries, in which case outbound Seatbelt rules restrict `network-outbound` to the declared remote TCP/UDP ports only.

### Linux `bubblewrap` (`internal/sandbox/bwrap.go`)

On Linux (verified in CI on Ubuntu 24.04 with unprivileged user namespaces):

- Mounts a fresh empty tmpfs root (`--tmpfs /`), bind-mounting system shared-library paths (`/usr`, `/lib`, `/lib64`, `/etc/ssl/certs`, `/etc/resolv.conf` when networked) **read-only** (`--ro-bind`), plus `--dev /dev` and `--proc /proc` (`--unshare-pid --die-with-parent --new-session`).
- Bind-mounts the plugin package directory **read-only** (`--ro-bind`) and the plugin's private work/data directory **read-write** (`--bind`). The operator's real `$HOME`, `~/.pwnterm`, `~/.ssh`, and workspace repositories **do not even exist in the mount namespace**.
- When `permissions.network` is empty, passes `--unshare-net`, giving the process an isolated loopback-only network namespace with zero external interfaces.

### Interaction with Host Egress & Proxy Kill-Switch

Kernel sandboxes and PwnTerm's Egress Proxy Kill-Switch cooperate fail-closed:

- If the operator has locked the global `/proxy` kill-switch, pinned a session proxy, or bound the active task to a named `ProxyProfile`, **network-enabled sandboxed binary adapters are refused at preflight** rather than allowing a raw binary inside shared Linux networking to dial around the pinned proxy.
- Offline sandboxed binary plugins (`permissions.network` empty) remain usable even while the host egress kill-switch is locked, because the kernel guarantees zero outbound packets.

## Enabling `bubblewrap` on Hardened Linux Distros

Ubuntu 23.10+ and certain hardened kernels restrict unprivileged user namespaces for `bwrap` via AppArmor (`kernel.apparmor_restrict_unprivileged_userns=1`). Run `pwnterm plugin doctor <id>` to test sandbox usability immediately; if `bwrap` reports a userns denial, install the distribution's `bubblewrap` package (which ships `/etc/apparmor.d/bwrap`) so `bwrap` works cleanly without relaxing system-wide kernel settings.
