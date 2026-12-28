> Canonical HTML: https://pwnterm.sh/docs/reference-commands-and-tools/ | Full index: https://pwnterm.sh/llms.txt

# Appendix B: CLI Subcommands, Slash Commands & 83 Agent Tools

Complete command-line and built-in tool reference for PwnTerm `v3.9.0`.

## Root CLI Flags (`pwnterm [flags] [prompt]`)

| Flag | Description |
| --- | --- |
| `-m, --model <provider/model>` / `--provider <id>` | Select model/provider (`deepseek/deepseek-chat`, `anthropic/claude-sonnet-4-20250514`, `ollama/qwen2.5-coder`, ...). |
| `--base-url <url>` / `--api-key <key>` | Custom OpenAI-compatible gateway URL and API key override. |
| `--task <id>` / `--roe <file>` | Bind session to `PWN-1` (`tsk_...`) and ratify a Rules of Engagement YAML/JSON contract. |
| `--proxy <url>` / `--proxy-llm` | Pin fail-closed egress proxy (`socks5://...`, `http://...`); `--proxy-llm` also tunnels LLM API calls. |
| `--workflow <mode>` | `attack` (default) \| `recon` \| `audit` \| `analysis` \| `report`. |
| `--readonly` | **Physical read-only boundary**: blocks `Bash`, file writes, installs, and active network mutations even with `--yes`. |
| `--disallow-tools <csv>` | Physically remove and block comma-separated tool names across the session and sub-agents. |
| `-p, --print` / `--json` | Headless one-shot run and pure JSONL event output. |
| `--resume <run-id\|last>` / `--max-turns <n>` | Resume from durable checkpoint or cap turns (`0` = unlimited). |
| `-y, --yes` / `--cwd <dir>` / `-v` / `-d` | Auto-approve standard prompts (never bypasses hard gates), set working dir, verbose, or debug mode. |

## All 26 CLI Subcommands

| Subcommand | Key Actions & Flags | Purpose |
| --- | --- | --- |
| `pwnterm config` | `show`, `set`, `profiles`, `use`, `delete-profile`, `path` | Manage provider profiles, role model overrides, proxy config, and `config.json`. |
| `pwnterm task` / `target` | `create\|list\|show\|scope` / `list\|approve\|deny` | Manage `PWN-1..N` scopes and sticky wildcard Target Gate approvals. |
| `pwnterm asset` / `finding` | `list [--task PWN-1]` | List discovered hosts/routes and verified vs candidate findings. |
| `pwnterm review` / `gate` | `[findings.json] --exit-code` / `--task <id> --fail-on high --sarif <f>` | **Deterministic finding skepticism** (`10`/`20`) and **CI/CD security gate** (`SARIF 2.1.0` + CVSS v3.1). |
| `pwnterm evidence` | `verify --task <id> --evidence <id> --result confirmed\|contradicted` | Operator-only evidence verification authority (cascading `[Re-review required]` on `contradicted`). |
| `pwnterm proof` | `export --finding <id> -o <f>`, `replay <f> --identities-file <f>` | Export and replay token-free, mutator-aware `pwnterm.proof-capsule/1` proofs (`0`/`10`/`20`/`30`/`40`). |
| `pwnterm report` / `verify-bundle` | `generate [--template standard\|sarif\|hackerone\|bugcrowd]`, `bundle` / `<zip>` | Export Markdown/HTML/SARIF/bounty reports, HMAC chain-of-custody ZIPs, and verify bundles offline. |
| `pwnterm plugin` | `catalog`, `add`, `setup`, `secret`, `use`, `inspect`, `doctor`, `keygen`, `sign`, `pack`, `task`, `render`, ... | Manage the 5 bundled plugins, real C2 + `0600` secrets, Ed25519 `.pwnterm-plugin` bundles, and grants. |
| `pwnterm tools` | `builtin`, `list`, `search`, `show`, `install`, `uninstall`, `ai` | Inspect all **83 built-in tools** and manage the **40 embedded CLI adapter** `SKILL.md` guides. |
| `pwnterm node` / `drone` / `hub` | `add --ssh`, `relay` / `--stdio`, `--connect` / `--tls-auto` | Zero-port SSH & TLS-pinned zero-key edge drones and self-hosted multi-node Hub. |
| `pwnterm daemon` / `notify` | `--listen`, `--tls-auto`, `--telegram-token` / `add\|list\|remove` | Headless Web Workspace API, Telegram bot, and signed Webhook/Feishu alerts. |
| `pwnterm approval` / `steer` | `list`, `decide <id>` / `<task-id> <directive>` | Resolve non-blocking L3 branch tickets and steer live runs. |
| `pwnterm runs` / `resume` | `[--task <id>]` / `[<run-id> \| --last]` | Inspect checkpointed runs/costs and resume safely without replaying mutations. |
| `pwnterm mcp` / `prompt` / `stats` / `doctor` | `list`, `tools` / `[aggressive\|relaxed\|guarded]` | Inspect generic MCP servers, prompt postures, workspace stats, and sandbox readiness. |
| `pwnterm backup` / `prune` / `update` / `version` / `completion` | `--output` / `--older-than 720h --yes` | Atomic `0600` DB backup, dry-run task pruning, SHA-256 self-update, version, and shell completions. |

## All 83 Built-In Agent Tools (`pwnterm tools builtin`)

PwnTerm mounts a **lean 15-tool resident core** by default; the remaining specialized primitives load instantaneously on demand via `ToolSearch` (plus dynamic `mcp__<plugin>__<tool>` tools when granted).

### 1. HTTP, Wire Protocol, Race, Mutators, OAST, Identities & Oracles (14)

| Tool | Role |
| --- | --- |
| `http_request` / `raw_http_request` | Scoped HTTP/HTTPS client with `role` attribution, and raw HTTP/1.1 wire-level framing probe (smuggling/header quirks). |
| `http_race_probe` | Barrier-synchronized HTTP/2 single-packet and HTTP/1.1 last-byte TOCTOU race engine (`race_probe_runs`). |
| `request_mutator` | Reusable declarative transforms + Seatbelt/`bwrap`-sandboxed `sandbox_js` / `sandbox_python` signing (`request_mutators`). |
| `ws_probe` | Gateway-enforced WebSocket & SSE probing with multi-identity CSWSH authorization matrices. |
| `oast_allocate` / `oast_poll` | Correlated out-of-band blind interaction allocation and polling (`oast_endpoints`, `oast_interactions`). |
| `traffic_replay_matrix` / `traffic_search` | Multi-role + `unauth` differential replay table, and FTS5 `trigram` HTTP history search (`traffic_fts`). |
| `run_oracle` | Executes **7 live deterministic Go oracles**: `bola-diff`, `bfla-write`, `unauth-exposure`, `auth-boundary`, `oast-callback`, `boolean-diff`, `timing-diff`. |
| `upsert_identity` / `list_identities` / `identity_session` | Store/mask role credentials and manage RFC-6265 browser cookie sync, canary health checks, and renewal macros. |
| `WebFetch` | Scoped URL fetcher returning clean bounded text (`proxy_profile` supported). |

### 2. World Graph, Recon, SAST-to-DAST, Offline Triage, ID Flow & Findings (26)

| Tool | Role |
| --- | --- |
| `sync_recon` | Distills `subfinder`/`httpx`/`naabu`/`nmap`/`ffuf`/`nuclei` output plus **OpenAPI 3, Swagger 2, GraphQL, and gRPC** specs into `assets` (incl. 11 `ai:*` LLM/vector/MCP service tags). |
| `js_recon` / `code_route_recon` / `openapi_diff` | JS bundle/sourcemap route & secret extractor; Express/Next.js/FastAPI/Flask/Spring/Gin/Laravel static route & guard mapper; and live-traffic shadow-route differ. |
| `ad_triage` / `cloud_audit` / `bin_triage` | Pure-Go offline BloodHound/Certipy ADCS (`ESC1..ESC8`) & Kerberos auditor; AWS IAM/K8s/Terraform auditor; and ELF/PE/Mach-O security mitigation & import inspector. |
| `id_flow_graph` / `vuln_intel` | Passive JSON object ID graph ranking cross-role BOLA targets (`resource_objects`), and offline SemVer advisory matcher (`vuln_advisories`). |
| `insert_assets` / `list_assets` / `list_untested_assets` | Upsert hosts/routes and query uncovered `Endpoint × Role` matrix cells. |
| `record_graph_edge` / `record_fact` / `memory_note` | Persist topology edges, provenance-checked facts, compaction-proof notes, and `/cleanup` target footprints (`record_cleanup`/`list_cleanup`/`update_cleanup`). |
| `propose_hypothesis` / `update_hypothesis` / `list_hypotheses` / `attack_paths` | Manage acyclic `depends_on` hypothesis DAGs and compute `evidence_backed` vs `possible` attack chains. |
| `report_finding` / `list_findings` / `record_evidence` / `record_retest` / `read_artifact_slice` | File `candidate` leads (with FIRST CVSS v3.1 vector, `counterevidence`, `assumptions`), link `TrustTarget` traffic/artifacts, log retests, and slice CAS blobs. |
| `manage_criteria` / `goal_met` | Track task completion criteria and signal verified completion. |

### 3. Shells, Listeners, Browser, Policy, Catalog/Plugins, C2 & Files (43)

| Group | Built-In Tools |
| --- | --- |
| **Shells, PTYs & Listeners (11)** | `Bash`; persistent PTY/tmux `session_open`, `session_send`, `session_read`, `session_resize`, `session_close`, `session_list`, `session_attach_info`; `listener_open`, `listener_list`, `listener_close`. |
| **Zero-MITM Browser (2)** | `browser` (25+ CDP actions + automatic HTTPS capture into `platform.db`, Web takeover, profiles) and `browser_agent`. |
| **Engagement Policy (4)** | `configure_engagement`, `configure_runtime`, `add_task_scope`, `propose_roe`. |
| **Sub-Agents & Planning (8)** | `Agent`, `TaskList`, `TaskGet`, `TaskKill`, `search_worker_traces`, `TodoWrite`, `EnterPlanMode`, `ExitPlanMode`. |
| **Progressive Arsenal & CLI Catalog (4 + `ToolSearch`)** | `ToolSearch` (on-demand schema loader), `Skill` (`pwnterm-tradecraft`, 15 `bughunt-*` & `plugin:*` playbooks), `tool_catalog` (`read-only` 40 CLI adapters + `Catalog (* = on PATH)`), `tool_install` (**live `[y/N]` approval** for `brew`/`apt`/`go`/`pipx`/`cargo` + `SKILL.md`), `AskUserQuestion`. |
| **Plugin Discovery & Approval (2)** | `plugin_search` (`read-only`, resident) and `plugin_install` (**live `[y/N]` ticket** for the 5 bundled plugins; secrets never model-supplied). |
| **C2 Broker `pwnterm-c2/1` (6)** | `c2_list_sessions`, `c2_list_listeners`, `c2_list_operations`, `c2_task_output`; live-ticket `c2_task_execute`, `c2_task_stop`. |
| **Workspace Files (6)** | `Read`, `Glob`, `Grep` (`read-only`); `Write`, `Edit`, `MultiEdit` (`~/.pwnterm` and host credentials hard-blocked). |

## Release Milestones (`v2.0` → `v3.9.0`)

- **`v3.9.0`**: Two-layer default **Operational Tradecraft & OPSEC (`pwnterm-tradecraft`)** (task-bound WAF-aware progressive recon, natural test personas, minimal non-destructive proof / no DB dumps, and `memory_note` target `/cleanup` ledger), **83 built-in tools** (`+ad_triage`, `+cloud_audit`, `+bin_triage`) & **15 MIT `bughunt-*` playbooks** (`+ad-adcs`, `+ad-kerberos`, `+cloud-iam`, `+privesc-linux`), true single-connection HTTP/2 single-packet race engine (`h2_single_packet`), FIRST CVSS v3.1 calculator + `SARIF 2.1.0` & HackerOne/Bugcrowd exports + `pwnterm gate` (26th CLI subcommand), `/remote` Web UI `Edit & Allow` HITL parameter rewrite & CAS screenshot media preview, runtime step/cost salvage (`ConcludeOnMaxTurns`, `RoleProfiles`, `[STALE SESSION]` guard, repetitive-line folding, control-token neutralization, 11 `ai:*` asset tags), HMAC `chain-of-custody.jsonl`, and 6-stage Capability Ladder + XBOW/CVE-Bench adapters.
- **`v3.8.0`**: Hybrid engagement storage (**Schema v22**: SQLite core index + `~/.pwnterm/engagements/<PWN-N>/` JSONL rollouts & standard asciinema v2 `<ses_id>.cast` recordings, retiring 21 high-churn SQLite tables `53 → 32`), Graph-Native Evidence (`pwnterm.evidence/1`) with read-time verification ledger synthesis, 4-Zone Attack Topology (`pwnterm.topology/1`), and the interactive **Attack Topology & Evidence Graph** Web UI (domain/RFC1918 subnet frames, multi-hop causal spotlight, oracle receipt drawer, and built-in `.cast` ANSI terminal player).
- **`v3.7.0`**: **80 built-in tools** (15 resident default + `ToolSearch`), `Catalog (* = on PATH)` binary probing + live-approved `tool_install` (40 CLI adapters), +12 SecOps primitives (`raw_http_request`, `http_race_probe`, `request_mutator`, `ws_probe`, `oast_allocate`/`oast_poll`, `js_recon`, `openapi_diff`, `code_route_recon`, `identity_session`, `id_flow_graph`, `vuln_intel`), zero-MITM Chrome CDP HTTPS capture into SQLite **Schema v21** (`traffic_fts`), **7 live deterministic oracles** (+`bfla-write`, `oast-callback`, `boolean-diff`, `timing-diff`) + mutator capsule replay, physical `--readonly` / `--disallow-tools` gates, and TSecBench v2.
- **`v3.6.0`**: Deterministic adversarial finding skepticism (`pwnterm review`, 25th CLI subcommand), sliding-window egress scope-drift detection, and TSecBench cross-pass `ChallengeState`.
- **`v3.3.0` – `v3.5.1`**: First-party plugin platform (`pwnterm-plugin.json` v1, Ed25519 `.pwnterm-plugin` bundles), macOS Seatbelt & Linux `bubblewrap` binary sandboxes, 5 bundled integrations (Caldera/Sliver C2 + `0600` `plugin-env` store), `plugin_search` + live-approved `plugin_install`, and `plugin doctor`.
- **`v3.0.0` – `v3.2.0`**: Server Truth (`candidate` vs `verified` vs `control`), Proof Capsule v1, 11 MIT `bughunt-*` playbooks, OpenAPI `Endpoint × Role` matrix, hypothesis DAGs, wildcard Target Gate, named `ProxyProfiles`, and Go CDP Controlled Browser + Web takeover.
- **`v2.0.0` – `v2.2.0`**: SQLite World Graph & `resume`, socket-level Egress Scope Gateway & proxy kill-switch, `/remote` Web Workspace, zero-key `drone`/`hub` fleet (`node` + `via`), and Kestrel benchmark lab.
