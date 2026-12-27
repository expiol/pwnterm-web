> Canonical HTML: https://pwnterm.sh/docs/plugins-authoring/ | Full index: https://pwnterm.sh/llms.txt

# Authoring, Signing & Packing Custom Plugins

Every custom PwnTerm plugin is an immutable directory, `.zip`, or single-file `.pwnterm-plugin` bundle governed by **`pwnterm-plugin.json`** (`schemaVersion: 1`).

## `pwnterm-plugin.json` Schema v1 Rules

Strict parser invariants: unknown or duplicate JSON keys rejected; caps enforced (`manifest ≤ 256 KiB`, `file ≤ 8 MiB`, `package ≤ 32 MiB`, `≤ 256 files`, `zip ratio ≤ 200x`); per-file SHA-256 hashes required (`pwnterm plugin hash ./my-plugin`).

- **`id`**: `^[a-z0-9][a-z0-9-]{1,47}$` (kebab-case, no underscores; `bughunt-` and `pwnterm-` reserved).
- **`kind`**: `playbook` | `report` | `stdio-mcp` | `http-mcp` | `c2-adapter`.
- **`entrypoint.type`**: `builtin` | `binary` | `http` (no shell command/args fields exist).

```json title="my-adapter/pwnterm-plugin.json"
{
  "schemaVersion": 1,
  "id": "corp-asset-kb",
  "version": "1.2.0",
  "name": "Corporate Asset Inventory MCP",
  "description": "Read-only CMDB host lookup",
  "license": "MIT",
  "kind": "stdio-mcp",
  "compat": { "pwnterm": ">=3.4.0 <4.0.0" },
  "capabilities": ["tools"],
  "entrypoint": { "type": "binary", "path": "bin/corp-asset-kb" },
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

## Specifications by Plugin Kind

| Kind | Signature | Runtime Contract & Boundaries |
| --- | --- | --- |
| **`playbook`** | SHA-256 pin (sig optional) | Task-authorized `SKILL.md` loaded via `Skill` `plugin:<id>`. Sidecar files restricted strictly to `manifest.files`. |
| **`report`** | SHA-256 pin (sig optional) | Rendered only by operator CLI (`pwnterm plugin render <id> --task PWN-1`) using deterministic placeholder substitution (zero template/script execution). |
| **`stdio-mcp`** | **Ed25519 / minisign required** | Launched in Seatbelt/`bubblewrap` (`30s` timeout, `1 MiB` frame / `256 KiB` result, `0` retries). Every declared tool must have `readOnly: true`, `risk: "read"`; undeclared server tools are dropped. Mounted as `mcp__<id>__<tool>` with `scopeArgs` RoE/Target Gate checks and taint fences. |
| **`http-mcp`** | **Ed25519 / minisign required** | Same read-only tool & `scopeArgs` enforcement over `https://` (or loopback `http://127.0.0.1`). Requires `host:port` in `permissions.network`, blocks cross-host redirects/DNS rebinding, and forbids `env:` secrets. |
| **`c2-adapter`** | **Ed25519 / minisign required** | Bridges an operator-run C2 over NDJSON JSON-RPC 2.0 (`pwnterm-c2/1`). Fixed 6-tool surface (`c2_list_sessions`, `c2_list_listeners`, `c2_list_operations`, `c2_task_output`, `c2_task_execute`, `c2_task_stop`). `execute`/`stop` require live interactive tickets, log idempotent `c2_actions` rows (`0` retries), and record `TrustAgent` artifacts only. |

## Signing & Packing `.pwnterm-plugin` Bundles

PwnTerm includes native Ed25519 key generation, signing, and single-file bundling:

```bash title="Keygen, Pack, Install & Verify"
pwnterm plugin keygen --name redteam-release
pwnterm plugin pack ./my-adapter --key redteam-release --out ./corp-asset-kb.pwnterm-plugin

# Dry-run, then install + enable + authorize task (pass --pubkey ./teammate.pub for external keys)
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1
pwnterm plugin verify corp-asset-kb
```
