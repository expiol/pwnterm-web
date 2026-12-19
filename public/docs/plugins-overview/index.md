> Canonical HTML: https://pwnterm.sh/docs/plugins-overview/ | Full index: https://pwnterm.sh/llms.txt

# Plugin Platform Architecture & v3.5 Quick Start

PwnTerm's plugin platform (`v3.3`–`v3.5`, `internal/plugin`) lets teams extend PwnTerm with custom tactical playbooks, report templates, read-only MCP knowledge/recon adapters, and approval-gated C2 bridges (MITRE Caldera, Sliver, custom)—**without** opening the supply-chain and prompt-injection holes common in unconstrained plugin marketplaces.

## Core Security Principles

1. **Operator-Only Mutation (Zero Model Self-Install)**: Only a human operator can install, enable, disable, or grant a plugin to a task. An agent sentinel (`internal/plugin/agentguard.go`) blocks the LLM from invoking `pwnterm plugin ...` or `pwnterm tools ...` inside `Bash` or PTY sessions, and `--yes` / `bypassPermissions` cannot widen a task's `allowedPlugins`.
2. **No Auto-Upgrade, No Remote Marketplace, No Install Hooks**: Packages are immutable, SHA-256-pinned snapshots extracted into `~/.pwnterm/plugins/packages/<id>/<version>/` and recorded in an atomic `0600` `~/.pwnterm/plugin-lock.json`. Installing a plugin executes **zero** post-install scripts.
3. **Mandatory Signatures for Executable Kinds**: Content packs (`playbook`, `report`) require a mandatory SHA-256 digest pin. Executable kinds (`stdio-mcp`, `http-mcp`, `c2-adapter`) require a verified cryptographic detached signature (Ed25519 / minisign).
4. **Mandatory OS Kernel Sandbox for Third-Party Binaries**: Any plugin with `entrypoint.type = "binary"` executes **exclusively** inside macOS Seatbelt (`/usr/bin/sandbox-exec`) or Linux `bubblewrap` (`bwrap`). If no kernel sandbox backend is usable, launch fails closed.

## The Four-Layer Authorization Gate

Before any plugin content loads or any adapter tool executes during a turn, four independent checks must pass:

```text
[Layer 1: Installed & Lockfile Verified]
   SHA-256 manifest/file/archive hashes + Ed25519 signature match plugin-lock.json
        │
        ▼
[Layer 2: Globally Enabled]
   Operator has enabled the plugin (`plugin enable` / `plugin use` / `plugin demo`)
        │
        ▼
[Layer 3: Bidirectional Task Grant]
   Task's `allowedPlugins` contains <plugin-id> (respecting `TaskRestricted`)
   AND plugin's `allowedTasks` (if restricted) permits <task-id>
        │
        ▼
[Layer 4: Per-Call Runtime Policy]
   • MCP: readOnly=true only, scopeArgs pass Target Gate & Egress Proxy kill-switch
   • C2:  read lists task-authorized; c2_task_execute / c2_task_stop require live
          interactive per-call operator approval ticket (never auto-approved!)
```

## 60-Second Onboarding: The 6 Embedded Offline Demos

Every `pwnterm` binary embeds six offline reference plugins—no repository clone or internet connection required:

| Demo ID | Kind | What It Demonstrates | Requirements |
| --- | --- | --- | --- |
| **`c2-mock`** | `c2-adapter` | Deterministic in-memory `pwnterm-c2/1` drill adapter (`c2_list_sessions`, per-call approval tickets, `mock:crash` / `mock:slow` / `mock:reject` fault paths). | None (zero network, offline). |
| **`c2-caldera`** | `c2-adapter` | First-party MITRE Caldera REST API v2 bridge (`/api/v2/agents`, abilities, operations; `command_kind=shell\|ability`). | `CALDERA_API_KEY` (+ optional `CALDERA_URL`; `127.0.0.1:8888` allowlisted by default). |
| **`c2-sliver`** | `c2-adapter` | Validates a real Sliver operator `.cfg` (`SLIVER_CONFIG`) in memory without logging keys and talks to an operator HTTP/JSON Sliver bridge. | `SLIVER_CONFIG` (+ optional `SLIVER_BRIDGE_URL`, `SLIVER_BRIDGE_TOKEN`). |
| **`mcp-cve-kb`** | `stdio-mcp` | Offline CVE lookup & search over a bundled fixture (`mcp__mcp-cve-kb__lookup-cve`, `mcp__mcp-cve-kb__search-cves`; undeclared write tools automatically dropped). | None (zero network, builtin stdio). |
| **`playbook-authz-review`** | `playbook` | Operator-reviewed IDOR/BOLA privilege-boundary methodology loaded on demand as `plugin:playbook-authz-review`. | None (read-only content pack). |
| **`report-executive-brief`** | `report` | Safe placeholder-only executive brief template rendered via `pwnterm plugin render` (no script execution). | None (operator CLI render). |

### Try Any Demo in One Step (`v3.5`)

```bash title="Offline Demo Walkthrough"
# 1. List all six embedded demos and their current installation state
pwnterm plugin examples

# 2. One-step install -> ephemeral local demo sign -> enable -> grant to PWN-1
pwnterm plugin demo mcp-cve-kb --task PWN-1
pwnterm plugin demo c2-mock --task PWN-1

# 3. Inspect permissions, signature fingerprint, tools, and task grant status
pwnterm plugin inspect c2-mock --task PWN-1
```

Inside an interactive TUI session bound to `PWN-1`, you can run the exact same commands via slash completion:

```text title="Interactive TUI /plugin Commands"
/plugin examples
/plugin demo mcp-cve-kb
/plugin list
/plugin inspect mcp-cve-kb
/plugin doctor c2-caldera
```

Now ask the agent in plain language: *"Look up CVE-2021-44228 using the CVE knowledge base plugin"* or *"List active C2 sessions from c2-mock"*.

## One-Command `plugin use` & Dry-Run Planning

Whether you have an already-installed plugin ID, a local plugin directory, a `.zip` archive, or a signed single-file `.pwnterm-plugin` bundle, `pwnterm plugin use` handles verification, installation, global enablement, and task authorization idempotently:

```bash title="Dry-Run & Enable a Custom Bundle"
# Preview every verification and permission step without writing to disk
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1 --dry-run

# Execute verify -> install -> enable -> grant to PWN-1
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1
```

> [!TIP]
> If a bundle is signed by a key in your local operator keyring (`~/.pwnterm/plugin-keys/`), `plugin use` recognizes and trusts it automatically. If an executable bundle was signed by an external teammate's key, pass `--pubkey ./teammate.pub` (and optional `--sha256 <digest>`) to pin trust explicitly.

## Diagnosing Issues with `plugin doctor`

Whenever a plugin tool does not appear or refuses to launch, run `pwnterm plugin doctor <id> --task <task-ref>` (or `/plugin doctor <id>`). It checks every gate item by item (`✓` / `✗` / `○`) without ever echoing secret environment values, and prints the **exact next command** to fix any missing step:

1. Package installed & manifest/file digests match `plugin-lock.json`
2. Cryptographic signature verified (for `stdio-mcp`, `http-mcp`, `c2-adapter`)
3. Globally enabled
4. Task `TaskRestricted` lock & bidirectional `allowedPlugins` / `allowedTasks` grant
5. OS kernel sandbox backend (`sandbox-exec` / `bwrap`) operational (for `entrypoint.type=binary`)
6. Required `permissions.secrets` (`env:VAR`) present and `egress` kill-switch unlocked (for network adapters)
