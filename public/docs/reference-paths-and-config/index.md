> Canonical HTML: https://pwnterm.sh/docs/reference-paths-and-config/ | Full index: https://pwnterm.sh/llms.txt

# Appendix A: File Paths, `config.json`, RoE & Environment

Canonical reference for `~/.pwnterm` (`PWNTERM_HOME`), `config.json` (v2), Rules of Engagement (`--roe`), and `PWNTERM_*` environment variables.

## `~/.pwnterm` Filesystem Layout

Sensitive files default to `0600` and directories to `0700`:

| Relative Path | Mode | Purpose |
| --- | --- | --- |
| `config.json` | `0600` | Model `profiles`, `activeProfile`, `workflow`, `promptStyle`, token budgets, `retry`, `proxy`, and `proxyProfiles`. |
| `platform.db` (`-wal`, `-shm`) | `0600` | Core SQLite World Graph (**Schema v22**, 32 relational/FTS5/authority tables): tasks, RoE, assets, identities, FTS5 `traffic_fts`, CAS blobs, OAST, mutators, race runs, ID flow, advisories, hypotheses, findings, evidence, and verification ledger. |
| `engagements/<PWN-N>/` | `0700` | Per-engagement hybrid files (`0600`): `engagement.json`, `topology.json` / `topology.jsonl` (`pwnterm.topology/1`), `evidence/<evd_id>.json` (`pwnterm.evidence/1`), `runs/<run_id>.jsonl`, `sessions/<ses_id>.cast` (asciinema v2), and `traces/<trc_id>.json`. |
| `usage.db` / `audit.log` | `0600` | Time-aware CNY/USD token cost ledger and append-only security audit log. |
| `plugin-lock.json` | `0600` | Atomic lockfile pinning plugin SHA-256 digests, Ed25519 key fingerprints, and enablement. |
| `plugins/packages/` & `archives/` | `0700` | Immutable read-only extracted plugins and retained `.pwnterm-plugin` / `.sig` archives. |
| `plugin-keys/` & `plugin-env/` | `0700` | Local Ed25519 keypairs (`0600` `.key`) and per-plugin `0600` `<id>.env` secret files. |
| `browser-profiles/<name>/` | `0700` | Persistent Controlled Browser profiles (drones isolate under `tasks/<sha256(taskID)[:32]>/<name>/`). |
| `skills/` & `tools/` | `0700` | Installed catalog adapter `SKILL.md` guides and `tools/installed.json` (`bughunt-*` and `pwnterm-*` built-ins cannot be shadowed). |
| `scratchpad/` & `backups/` | `0700` | Temporary tool workspace (wiped on global proxy drop) and `pwnterm backup` snapshots. |
| `mcp.json` / `update-check.json` | `0600` | Generic operator MCP server config and 24h release check cache (`prompt-history.jsonl` stores TUI history). |

## `config.json` v2 Schema

```json title="~/.pwnterm/config.json"
{
  "version": 2,
  "activeProfile": "deepseek-main",
  "profiles": {
    "deepseek-main": {
      "provider": "openai-compatible",
      "providerId": "deepseek",
      "baseUrl": "https://api.deepseek.com/v1",
      "apiKey": "sk-...",
      "model": "deepseek-chat",
      "fallbacks": ["claude-backup"]
    }
  },
  "promptStyle": "auto",
  "workflow": "attack",
  "permissionMode": "default",
  "maxTurns": 0,
  "contextWindow": 0,
  "contextReserveTokens": 16384,
  "keepRecentTokens": 24576,
  "proxy": { "url": "", "includeLlm": false },
  "proxyProfiles": {
    "corp-socks": {
      "url": "socks5h://${SOCKS_USER}:${SOCKS_PASS}@10.20.0.1:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1"]
    },
    "burp": { "url": "http://127.0.0.1:8080" }
  }
}
```

- **`promptStyle`**: `"auto"` | `"aggressive"` | `"relaxed"` | `"guarded"`.
- **`workflow`**: `"attack"` | `"recon"` | `"audit"` | `"analysis"` | `"report"`.
- **`permissionMode`**: `"default"` | `"plan"` | `"bypass"` (never overrides `--readonly`, `--disallow-tools`, plugin/tool installs, proxy allowlists, or C2 tickets).
- **`proxyProfiles.<id>.url`**: `http://`, `https://`, `socks5://`, `socks5h://` (`${ENV}` resolved in memory only; `includeLlm: true` is global-`proxy`-only).

## Rules of Engagement (`--roe`) YAML Example

```yaml title="roe.yaml"
version: 1
engagement: "Acme Q4 API Assessment"
scope:
  include: ["api.acme.test", "*.staging.acme.test", "10.24.0.0/24"]
  exclude: ["api.acme.test/api/v1/internal/purge", "pci-prod.staging.acme.test"]
  allowed_ports: [80, 443, 8080, 8443]
  allow_private_ips: true
window:
  not_before: "2026-12-01T00:00:00Z"
  expires_at: "2026-12-31T23:59:59Z"
limits:
  max_requests_per_second: 25
policies:
  allow_destructive: false
  allow_dos: false
  target_gate: true
```

## Environment Variables (`PWNTERM_*`)

| Variable | Effect |
| --- | --- |
| `PWNTERM_HOME` | Override `~/.pwnterm` runtime directory. |
| `PWNTERM_EGRESS_PROXY` | Pin session fail-closed outbound tool proxy URL. |
| `PWNTERM_NO_UPDATE_CHECK` / `PWNTERM_WEB_UPDATE` | Set `PWNTERM_NO_UPDATE_CHECK=1` to skip 24h checks; `PWNTERM_WEB_UPDATE=0` disables `/remote` updates. |
| `PWNTERM_DAEMON_TOKEN` | Bearer token for `pwnterm daemon`. |
| `PWNTERM_HUB_ADMIN_USER` / `PWNTERM_HUB_ADMIN_PASS` | Bootstrap admin credentials for `pwnterm hub` (min 8-char password). |
| `PWNTERM_TELEGRAM_TOKEN` / `PWNTERM_TELEGRAM_CHAT_ID` | Single-chat Telegram controller credentials for `pwnterm daemon`. |
| `PWNTERM_BROWSER_HEADED` / `PWNTERM_BROWSER_RECORDING` | `HEADED=1` defaults Chrome to visible windows; `RECORDING=0` disables local 300-frame JPEG screencasts. |
| `PWNTERM_BROWSER_PROFILES_DIR` / `PWNTERM_PROOF_IDENTITIES_FILE` | Override browser profile directory or default `pwnterm proof replay` identities file. |
