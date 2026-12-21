> Canonical HTML: https://pwnterm.sh/docs/plugins-authoring/ | Full index: https://pwnterm.sh/llms.txt

# Authoring, Signing & Packing Custom Plugins

Every PwnTerm plugin is an immutable directory, `.zip`, or signed `.pwnterm-plugin` bundle rooted by a single strict manifest: **`pwnterm-plugin.json`** (`schemaVersion: 1`).

## Strict `pwnterm-plugin.json` Schema v1

`ParseManifest` enforces `DisallowUnknownFields`, duplicate-JSON-key rejection, trailing-byte rejection, size caps (`manifest ≤ 256 KiB`, `single file ≤ 8 MiB`, `package ≤ 32 MiB`, `≤ 256 files`, `zip compression ratio ≤ 200x`), and per-file SHA-256 verification.

- **`id` Grammar**: `^[a-z0-9][a-z0-9-]{1,47}$` (lowercase kebab-case, **no underscores**, so `mcp__<plugin-id>__<tool>` never has delimiter ambiguity; prefixes `bughunt-` and `pwnterm-` are reserved).
- **`kind` Values**: `playbook` | `report` | `stdio-mcp` | `http-mcp` | `c2-adapter`.
- **`entrypoint.type` Values**: `builtin` | `binary` | `http` (no arbitrary shell `command`/`args` field exists in schema v1!).

### Annotated Manifest Example (`stdio-mcp` Sandboxed Binary)

```json title="my-adapter/pwnterm-plugin.json"
{
  "schemaVersion": 1,
  "id": "corp-asset-kb",
  "version": "1.2.0",
  "name": "Corporate Asset Inventory MCP",
  "description": "Read-only lookup over internal CMDB export",
  "license": "MIT",
  "kind": "stdio-mcp",
  "compat": {
    "pwnterm": ">=3.4.0 <4.0.0"
  },
  "capabilities": ["tools"],
  "entrypoint": {
    "type": "binary",
    "path": "bin/corp-asset-kb"
  },
  "permissions": {
    "spawn": true,
    "network": ["cmdb.corp.internal:443"],
    "secrets": ["env:CMDB_READ_TOKEN"],
    "pluginData": true
  },
  "tools": [
    {
      "name": "lookup-host",
      "description": "Query CMDB metadata for an in-scope hostname",
      "readOnly": true,
      "risk": "read",
      "scopeArgs": ["host"]
    }
  ],
  "files": {
    "bin/corp-asset-kb": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  }
}
```

> [!TIP]
> Compute exact `files` digests or package pins anytime with `pwnterm plugin hash ./my-adapter`.

## The Five Plugin Kinds

### 1. `playbook` — Tactical Skill Content Pack

- **Purpose**: Distributes team-specific assessment methodologies (`SKILL.md` + optional sidecar reference files listed in `files`).
- **Rules**: Unsigned allowed (with mandatory SHA-256 pin at install). Never auto-injected into global prompts; loaded only on tasks where the operator granted the plugin, via `Skill` name `plugin:<id>`. Sidecar loads are restricted strictly to paths declared in `manifest.files`.

```json title="Playbook Manifest Excerpt"
{
  "kind": "playbook",
  "capabilities": ["playbook"],
  "playbook": { "skill": "SKILL.md" },
  "files": { "SKILL.md": "<64-hex-sha256>" }
}
```

### 2. `report` — Safe Placeholder Report Pack

- **Purpose**: Custom customer/compliance report formats (`markdown`, `html`, or `json`).
- **Rules**: Rendered exclusively by the operator CLI (`pwnterm plugin render <id> --task PWN-1`), never by the agent. Uses **pure deterministic placeholder substitution**—Go `text/template` execution, scripts, and includes are never evaluated.

### 3. `stdio-mcp` & 4. `http-mcp` — Read-Only MCP Tool Adapters

PwnTerm runs plugin MCP servers through a dedicated hardened launcher (`internal/plugin/mcplauncher`), completely separate from generic developer MCP tools:

- **Strictly Read-Only**: Every entry in `manifest.tools` must declare `"readOnly": true` and `"risk": "read"`. Any tool returned by the MCP server at runtime that is omitted from `manifest.tools` is **silently dropped**, and server-advertised `readOnlyHint` is never trusted over the manifest.
- **Namespacing & Taint Fencing**: Tools mount as `mcp__<plugin-id>__<tool-name>` (tool names also enforce `^[a-z0-9][a-z0-9-]{0,63}$`). Every tool response is capped (`1 MiB` frame / `256 KiB` result, `30s` timeout, `0` auto-retries, process-group kill on timeout) and wrapped inside untrusted target-data fences.
- **`scopeArgs` & Egress Enforcement**: Parameter names listed in `scopeArgs` (e.g., `["host", "url"]`) undergo strict type + active task Scope/RoE + Target Gate validation **before** the MCP call is dispatched. If the host egress gateway is kill-switch-locked or pinned to a task `ProxyProfile`, network-enabled MCP adapters fail closed rather than bypassing the tunnel.
- **`http-mcp` Transport Hardening**: Accepts `https://` (or loopback `http://127.0.0.1`) only, requires the endpoint `host:port` to appear in `permissions.network`, blocks cross-host redirects, and pins resolved IPs against DNS rebinding and cloud metadata addresses.

### 5. `c2-adapter` — The `pwnterm-c2/1` Broker Protocol

PwnTerm bundles **zero** implants, payloads, or C2 listeners. Instead, `kind: "c2-adapter"` bridges an existing operator-run C2 server (Caldera, Sliver bridge, or custom framework) over a narrow **NDJSON JSON-RPC 2.0** stdio contract (`pwnterm-c2/1`):

- **Fixed Six-Method Surface (No Arbitrary RPC Passthrough)**:
  `handshake`, `list_sessions`, `list_listeners`, `list_operations`, `task_execute`, `task_output`, `task_stop` — exposed to the agent only as the six fixed tools `c2_list_sessions`, `c2_list_listeners`, `c2_list_operations`, `c2_task_execute`, `c2_task_output`, and `c2_task_stop` (filtered to the subset declared in `manifest.c2.operations`).
- **Mandatory Live Per-Call Approval Tickets**: Read listings (`c2_list_*`, `c2_task_output`) check task + plugin authorization. Mutating operations (`c2_task_execute`, `c2_task_stop`) **always** present a full interactive operator ticket showing `plugin`, `version`, `session`, `host`, `operation`, `command`, and full `args`. `--yes`, `AutoApprove`, `bypassPermissions`, and non-interactive `-p` runs **always deny** `c2_task_execute` and `c2_task_stop`.
- **Idempotent State Machine & Evidence Boundary**: Every execution writes an action-ID-unique row in `c2_actions` (`pending` → `accepted` → `completed` | `stopped` | `failed` | `unknown_crash`; zero automatic retries on crash so commands never double-fire). Outputs are stored as artifacts + `TrustAgent` evidence and **never** auto-promote findings or mutate World Graph edges.

## Signing & Single-File `.pwnterm-plugin` Packaging (`v3.5`)

PwnTerm includes native Ed25519 key generation, detached signing (over BLAKE2b-512 / canonical manifest digests), and single-file bundle packing—no external `openssl` or `minisign` binary needed:

```bash title="End-to-End Plugin Packaging Workflow"
# 1. Generate an operator Ed25519 keypair (0600 PKCS#8 under ~/.pwnterm/plugin-keys/)
pwnterm plugin keygen --name redteam-release

# 2. Option A: Pack a self-contained .pwnterm-plugin bundle (manifest + pubkey + sig + files)
pwnterm plugin pack ./my-adapter --key redteam-release --out ./corp-asset-kb.pwnterm-plugin

#    Option B: Or create a detached signature (.sig written OUTSIDE the package dir)
pwnterm plugin sign ./my-adapter --key redteam-release

# 3. Validate with dry-run, then install + enable + authorize for PWN-1 in one command
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1

# 4. Re-verify lockfile integrity anytime
pwnterm plugin verify corp-asset-kb
```


## Real C2 Setup, Secret Store & Agent-Approved Installs (`v3.5.1`)

### Bundled first-party plugins: `catalog` / `add` / `setup`

`pwnterm plugin catalog` lists the five real bundled packages (`c2-caldera`, `c2-sliver`, `mcp-cve-kb`, `playbook-authz-review`, `report-executive-brief`) with requirements and the exact next command. `pwnterm plugin add <id> --task PWN-1` installs/enables/authorizes a no-config bundled plugin (`mcp-cve-kb`, playbook/report) with your persistent local operator key (`default`, auto-created; `official=false`). Real C2 needs your own endpoint/config:

```bash
pwnterm plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1
pwnterm plugin setup c2-sliver --config ~/sliver.cfg --bridge-url https://bridge.example:8443 --task PWN-1
```

`setup` validates the URL/config (https non-loopback, loopback http; no credentials/query/fragment; metadata/link-local blocked; Sliver `.cfg` JSON + PEM), rewrites `permissions.network` to the URL's `host:port`, signs the configured manifest with your local operator key, installs through `Store.Install`, enables it and (with `--task`) authorizes the task. Same config is idempotent; a different config requires `plugin remove` first. `--dry-run` writes nothing; `--no-store` skips the env file and prints export hints; `--api-key-env`, `--api-key-stdin`, `--bridge-token-env`, `--bridge-token-stdin`, `--key` override inputs/keys.

### Operator plugin-env secret store

`plugin setup` reads the Caldera API key (or optional Sliver bridge token) from a hidden terminal prompt, `--api-key-stdin`/`--api-key-env`, an existing stored value, or the process env. Values are stored only in:

```text
~/.pwnterm/plugin-env/<id>.env     # 0600 file / 0700 dir, atomic, symlink-safe
```

Only manifest-declared `permissions.secrets` (`env:VAR`) names are stored/injected; process env wins over stored values; `plugin remove` deletes the env file. `pwnterm plugin secret set|clear|list <id> ...` (TUI `/plugin secret set|clear|list`) manages the store; `set` uses a hidden prompt or `--stdin`; `list`/`doctor` show only `set (env)`, `set (stored, hidden)`, or `not set`. Secrets never appear in the manifest, lockfile, audit log, errors, or model context. **`http-mcp` cannot declare `env:` secrets** (no header-injection mapping exists); such manifests are rejected instead of false-green.

### Agent `plugin_search` + operator-approved `plugin_install`

- `plugin_search` is a read-only, always-resident tool available to the main agent and sub-agents. It searches the real bundled catalog and installed plugins by capability/keyword, returning requirements, installed/enabled state, fresh task authorization, secret env **names** set/missing (never values), and whether the agent may propose an install. Internal test adapters and arbitrary bundles are never returned.
- `plugin_install` is main-agent-only and discovered via `ToolSearch "plugin_install"`. The agent may **propose** installing one bundled first-party plugin (`mcp-cve-kb`, playbook/report packs, `c2-caldera` with `url`, `c2-sliver` with `config` + `bridge_url`); arbitrary bundles/dirs/URLs and test-only adapters are rejected. Every call shows a live approval card (id/version/kind, bundled source + SHA-256, permissions/network/secret names, task, URL/config/bridge URL, action = install + enable + task allow) and proceeds only on an operator `y`. `--yes`, `AutoApprove`, `bypassPermissions`, non-interactive/print/JSON/daemon, sub-agents and plan mode cannot bypass it. The approval is a one-shot 2-minute ticket bound to the exact request; RoE kill-switch/expiry/explicit `local_admin` deny and taint/injection warnings run before the card; non-interactive runs are denied before any config file is read. The model never supplies API keys/tokens — a missing required secret returns the operator `/plugin secret set <id> <VAR>` command. C2 `execute`/`stop` still requires its own live per-call approval.
