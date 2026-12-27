> Canonical HTML: https://pwnterm.sh/docs/plugins-overview/ | Full index: https://pwnterm.sh/llms.txt

# Plugin Platform Architecture & Bundled Setup

PwnTerm's plugin platform (`internal/plugin`) extends tasks with tactical playbooks, report templates, read-only MCP adapters, and approval-gated C2 bridges (MITRE Caldera, Sliver, custom) without supply-chain hooks or silent model mutations. Core PwnTerm works out of the box with zero plugins enabled.

## Security Principles & 4-Layer Authorization Gate

1. **Layer 1 — Lockfile & Signatures**: Packages extract immutably into `~/.pwnterm/plugins/packages/<id>/<version>/` and pin SHA-256 digests in `0600` `~/.pwnterm/plugin-lock.json` with **zero install scripts**, **zero auto-upgrades**, and **zero remote marketplaces**. Executable kinds (`stdio-mcp`, `http-mcp`, `c2-adapter`) require verified Ed25519 / minisign signatures.
2. **Layer 2 — Global Enablement**: Explicitly enabled by the operator (`plugin add` / `setup` / `use` / `enable`, or a live-approved `plugin_install`).
3. **Layer 3 — Bidirectional Task Grant**: Both the task's `allowedPlugins` (honoring `TaskRestricted`) and the plugin's `allowedTasks` must authorize the active task.
4. **Layer 4 — Per-Call Runtime Policy & OS Sandbox**:
   - Third-party `entrypoint.type = "binary"` adapters run exclusively inside macOS Seatbelt or Linux `bubblewrap` (fail-closed if unavailable).
   - MCP tools enforce `readOnly: true`, `scopeArgs` Target Gate checks, and Egress Proxy kill-switch locks.
   - `c2_task_execute` and `c2_task_stop` always require a live per-call interactive `[y/N]` approval ticket.

## 5 Bundled First-Party Plugins

Embedded inside every `pwnterm` binary (`pwnterm plugin catalog` / `/plugin catalog`):

| ID | Kind | Purpose | Setup Command / Requirements |
| --- | --- | --- | --- |
| **`c2-caldera`** | `c2-adapter` | MITRE Caldera REST API v2 bridge (`shell` & `ability` ops). | `pwnterm plugin setup c2-caldera --url https://...` + `CALDERA_API_KEY` |
| **`c2-sliver`** | `c2-adapter` | Validates Sliver `.cfg` in memory + bridges operator HTTP/JSON Sliver proxy. | `pwnterm plugin setup c2-sliver --config ~/sliver.cfg --bridge-url https://...` |
| **`mcp-cve-kb`** | `stdio-mcp` | Offline read-only CVE lookup (`mcp__mcp-cve-kb__lookup-cve` / `search-cves`). | `pwnterm plugin add mcp-cve-kb --task PWN-1` (offline) |
| **`playbook-authz-review`** | `playbook` | Privilege-boundary review methodology (`Skill` `plugin:playbook-authz-review`). | `pwnterm plugin add playbook-authz-review --task PWN-1` |
| **`report-executive-brief`** | `report` | Safe placeholder executive template (`pwnterm plugin render`). | `pwnterm plugin add report-executive-brief --task PWN-1` |

## Real C2 Setup & `0600` Operator Secret Store

```bash title="Configure C2 + Store Secrets Securely"
# Validates HTTPS/loopback URL, pins permissions.network = host:port, signs with local key, enables & grants task
pwnterm plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1
pwnterm plugin setup c2-sliver --config ~/sliver.cfg --bridge-url https://bridge.example:8443 --task PWN-1

# Manage secrets in ~/.pwnterm/plugin-env/<id>.env (0600, atomic, symlink-safe; process env takes precedence)
pwnterm plugin secret set c2-caldera CALDERA_API_KEY
pwnterm plugin secret list c2-caldera
```

Only manifest-declared `permissions.secrets` (`env:VAR`) names are stored or injected (`http-mcp` manifests declaring `env:` secrets are rejected). Secret values never enter manifests, lockfiles, logs, `doctor` output, or model context. For custom bundles, run `pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1 [--dry-run]`.

## Agent Discovery (`plugin_search`) & Live-Approved `plugin_install`

- **`plugin_search`** *(resident, read-only, main + sub-agents)*: Queries the 5 bundled plugins and installed packages, returning requirements, task grant state, and secret **names** (`set` vs `missing`, never values).
- **`plugin_install`** *(main session only, loaded via `ToolSearch`)*: Proposes installing one bundled first-party plugin. Enforces task RoE/taint preflight and displays a live approval card (ID, SHA-256, `permissions.network`, secret names, task). Proceeds **only** on a live operator `y` (2-minute one-shot ticket; `--yes`, `bypassPermissions`, `--readonly`, `plan` mode, sub-agents, and `-p`/`--json` always fail closed). Missing secrets prompt the operator to run `/plugin secret set <id> <VAR>`.

## Diagnostics (`plugin doctor`)

Run `pwnterm plugin doctor <id> --task PWN-1` (or `/plugin doctor <id>`) to verify lockfile digests, Ed25519 signatures, enablement, task grants, Seatbelt/`bwrap` sandbox readiness, secret presence, and C2 URL/allowlist alignment item by item (`✓` / `✗` / `○`).
