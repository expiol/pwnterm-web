> Canonical HTML: https://pwnterm.sh/docs/everyday-use/ | Full index: https://pwnterm.sh/llms.txt

# Everyday Use: CLI, Slash Commands & Tasks

Drive engagements conversationally in the TUI while using deterministic CLI flags and subcommands for read-only audits, CI gates, and offline verification.

## Conversational Setup & Physical Session Boundaries

Ask in plain English to adjust runtime settings via `pwnterm-settings` (`configure_engagement` / `configure_runtime`), such as pinning a proxy, adding scope exclusions, capping task budget at `¥35 CNY`, or enrolling an SSH jumpbox.

For hard non-negotiable session limits, enforce physical CLI boundaries at startup:

```bash title="Physical Read-Only & Tool-Denylist Boundaries"
# Strictly read-only session: blocks Bash, file writes, installs, and active network mutations even with --yes
pwnterm --readonly --task PWN-1

# Physically remove and block specific tools from the session and sub-agents
pwnterm --disallow-tools Bash,session_open,tool_install,plugin_install --task PWN-1
```

## Interactive Slash Palette (`/`)

Type `/` on an empty prompt line for fuzzy search and `Tab` completion:

| Command | Subcommands | Purpose |
| --- | --- | --- |
| `/model` / `/profile` | `<provider>`, `--proxy`, `<profile>` | Switch active model/provider, session proxy, or saved `config.json` profile. |
| `/mode` / `/prompt` | `attack\|recon\|audit\|analysis\|report` | Switch workflow posture or override `auto\|aggressive\|relaxed\|guarded` framing. |
| `/task` | `list`, `show`, `use`, `create`, `scope` | Manage `PWN-1..N` tasks and authorized target scopes. |
| `/roe` / `/targets` | `show\|explain\|stop\|resume`, `approve\|deny` | Inspect RoE hash, test URL rules, trigger emergency stop, or resolve wildcard Target Gate hosts. |
| `/proxy` | `status`, `custom`, `reconnect`, `profiles`, `task` | Control the global proxy kill-switch and named per-task `ProxyProfiles`. |
| `/plugin` | `catalog`, `add`, `setup`, `secret`, `use`, `doctor` | Manage bundled integrations, real C2 setup, `0600` secrets, and readiness checks. |
| `/finding` / `/report` | `list`, `markdown\|html\|zip\|executive\|technical` | Inspect verified vs candidate findings and export deliverables. |
| `/remote` | `local` | Launch and open the authenticated local Web Workspace (`127.0.0.1`). |
| `/context` / `/compact` | `set <tokens\|auto>`, `reserve`, `keep` | Tune token budgets or flush facts to SQLite and rehydrate a compacted context window. |
| `/permissions` | `default`, `plan`, `bypass` | Set confirmation mode (hard gates on plugins, proxy allowlists, `--readonly`, and C2 always hold). |
| `/runs` / `/resume` / `/jobs` | `last`, `<id>`, `kill <id>` | Inspect or resume checkpointed runs and manage background sub-agents. |
| `/board` / `/why` / `/timeline` | *(none)* | View live asset/finding counters, egress drift/blocks, scheduler rationale, and timeline. |
| `/copy` / `/open` / `/update` | *(none)* | Copy clean output, open URLs/reports, or run the proxy-aware SHA-256 self-updater. |

## Task Lifecycle, Budgets & Headless Runs

Each task (`PWN-1`, `PWN-2`, ...) isolates credentials, traffic, proxy allowlists, and plugin grants:

```bash title="Task Management, Finding Review & Headless JSON"
pwnterm task create "Acme Q4 API Audit" --scope "api.acme.test,*.staging.acme.test,!api.acme.test/v1/admin/destroy"
pwnterm --task PWN-1

# Run deterministic adversarial skepticism checks before reporting (CI exit codes: 10 refuted, 20 needs-evidence)
pwnterm review --task PWN-1 --exit-code

# Headless one-shot JSON event stream
pwnterm -p "Re-verify invoice BOLA on staging" --task PWN-1 --roe ./roe.yaml --max-turns 20 --json > events.jsonl
```

- **Native CNY & USD Budgets**: Set `maxCostCny` (exact time-aware RMB pricing for DeepSeek/regional APIs) or `maxCostUsd`; enforced before every model turn and persisted across `pwnterm resume`.
- **Compaction Rehydration**: `/compact` queries `platform.db` live so active scope, RoE hash, proxy locks, role names, session handles, dead ends, and untested coverage cells never drop out of memory.

## Database Hygiene (`backup`, `prune`, `doctor`)

```bash title="Workspace Maintenance"
pwnterm backup --output ~/backups/pwnterm-2026-12.db   # Atomic 0600 SQLite snapshot
pwnterm prune --older-than 720h                        # Dry-run pruning of completed tasks >30d
pwnterm prune --older-than 720h --yes                  # Execute after reviewing dry-run
```
