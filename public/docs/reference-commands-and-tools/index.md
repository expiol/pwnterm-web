> Canonical HTML: https://pwnterm.sh/docs/reference-commands-and-tools/ | Full index: https://pwnterm.sh/llms.txt

# Appendix B: CLI Subcommands, Slash Commands & 67 Agent Tools

Complete command-line and tool-surface cheat sheet for PwnTerm `v3.5.1`.

## Root CLI Flags (`pwnterm [flags] [prompt]`)

| Flag | Description |
| --- | --- |
| `-m, --model <provider/model>` | Model ID or `provider/model` (e.g., `deepseek/deepseek-chat`, `anthropic/claude-sonnet-4-20250514`, `ollama/qwen2.5-coder`). |
| `--provider <id>` | Provider catalog ID (`deepseek`, `anthropic`, `openai`, `gemini`, `openrouter`, `ollama`, ...). |
| `--base-url <url>` / `--api-key <key>` | Custom OpenAI-compatible gateway URL and API key override. |
| `--context-window <tokens>` | Context window override (`300k`, `1m`; default `0` auto-detects from model metadata). |
| `--task <id>` | Bind session directly to an engagement task (`PWN-1` or `tsk_...`). |
| `--roe <file>` | Ratify and enforce Rules of Engagement YAML/JSON file. |
| `--proxy <url>` | Hard-pin fail-closed outbound egress proxy (`socks5://127.0.0.1:1080`, `http://127.0.0.1:8080`). |
| `--proxy-llm` | Route Model API (LLM) requests through `--proxy` as well. |
| `--workflow <mode>` | Initial workflow posture: `attack` (default) \| `recon` \| `audit` \| `analysis` \| `report`. |
| `-p, --print` | Non-interactive headless one-shot execution mode. |
| `--json` | Emit machine-readable JSON event lines (suppresses TUI chrome and update notices). |
| `--resume <run-id\|last>` | Resume an interrupted durable run from its latest safe-point checkpoint. |
| `--max-turns <n>` | Optional turn cap per prompt (`0` = unlimited). |
| `-y, --yes` | Auto-approve standard tool confirmations (never widens `allowedPlugins`, `allowedProxyProfiles`, or `c2_task_execute`). |
| `--cwd <dir>` / `-v, --verbose` / `-d, --debug` | Working directory override, verbose tool telemetry, and debug diagnostics. |

## All 24 CLI Subcommands

| Subcommand | Sub-Actions & Key Flags | Purpose |
| --- | --- | --- |
| `pwnterm config` | `show`, `set`, `profiles`, `use <name>`, `delete-profile`, `path` | Manage saved provider profiles, proxy settings, and `config.json`. |
| `pwnterm task` | `create`, `list`, `show <id>`, `scope` | Create and inspect engagement tasks (`PWN-1..N`) and target scopes. |
| `pwnterm target` | `list`, `approve <host>`, `deny <host>` | Operator-only wildcard Target Gate management (`deny` is sticky). |
| `pwnterm asset` | `list [--task PWN-1]` | List discovered hosts, ports, services, and OpenAPI endpoint templates. |
| `pwnterm finding` | `list [--task PWN-1]` | List verified findings and candidate leads. |
| `pwnterm evidence` | `verify --task <id> --evidence <id> --result <confirmed\|contradicted>` | Operator-only evidence verification authority (`verified_by=operator`). |
| `pwnterm proof` | `export --finding <id> -o <file>`, `replay <file> --identities-file <f>` | Export and replay token-free `pwnterm.proof-capsule/1` regression proofs (exits `0`/`10`/`20`/`30`/`40`). |
| `pwnterm report` | `generate [--template standard\|executive\|technical]`, `bundle`, `findings-csv` | Generate Markdown/HTML reports, redacted ZIP evidence bundles, or CSV exports. |
| `pwnterm verify-bundle` | `<bundle.zip> [--json]` | Offline SHA-256 & verification-authority auditor for exported evidence ZIPs. |
| `pwnterm plugin` | `catalog`, `add`, `setup c2-caldera\|c2-sliver`, `secret set\|clear\|list`, `use`, `inspect`, `doctor`, `install`, `enable`, `disable`, `remove`, `list`, `show`, `verify`, `hash`, `keygen`, `sign`, `pack`, `task [allow\|deny\|list\|restrict]`, `render`, `help` | Real plugin catalog/C2 setup + 0600 secret store, Ed25519 `.pwnterm-plugin` bundler, per-task grants, and report renderer. |
| `pwnterm node` | `add --ssh <user@host:port>`, `list`, `relay`, `remove` | Enroll SSH zero-port drones, configure default `via` pivot relays, or revoke nodes. |
| `pwnterm drone` | `--stdio`, `--connect wss://... --tls-fingerprint sha256:... --token-stdin` | Run stateless, zero-API-key, zero-DB remote execution drone. |
| `pwnterm hub` | `--listen`, `--tls-auto`, `--admin-user`, `--admin-pass`, `--mint-runtime-token` | Self-hosted multi-machine Kanban, Asset/Proof Vault, and Reverse CLI Hub. |
| `pwnterm daemon` | `--listen`, `--tls-auto`, `--token`, `--allow-cidr`, `--telegram-token` | Headless autonomous daemon, Web Workspace API, and Telegram controller. |
| `pwnterm approval` | `list`, `decide <id> --approve\|--deny` | Inspect and resolve non-blocking L3 hypothesis branch tickets. |
| `pwnterm steer` | `<task-id> <instruction...>` | Push a live steering directive into a running task's Steering Inbox. |
| `pwnterm runs` | `[--task <id>] [--limit 25] [--json]` | List durable checkpointed agent runs and accumulated costs. |
| `pwnterm resume` | `[<run-id> \| --last]` | Recover and continue an interrupted run without replaying mutating calls. |
| `pwnterm tools` | `builtin`, `list`, `search`, `show`, `install`, `uninstall`, `ai` | Inspect the 67 built-in tools and manage embedded tool adapter `SKILL.md` guides. |
| `pwnterm mcp` | `list`, `tools` | Inspect generic operator-configured MCP servers (`~/.pwnterm/mcp.json`). |
| `pwnterm prompt` | `[aggressive \| relaxed \| guarded]` | Inspect the three provider-category system prompt templates. |
| `pwnterm notify` | `add`, `list`, `remove` | Manage signed outbound Webhook and Feishu alert channels. |
| `pwnterm stats` / `doctor` | *(none)* | Print workspace counters or run full environment & sandbox health checks. |
| `pwnterm backup` / `prune` / `update` / `version` / `completion` | `--output`, `--older-than 720h --yes` | Atomic `0600` DB backup, dry-run-first terminal task pruning, SHA-256 self-update, version info, and shell completions. |

## All 67 Built-In Agent Tools (`pwnterm tools builtin`)

Dynamic plugin MCP tools (`mcp__<plugin-id>__<tool>`) mount in addition to these 67 compiled-in tools when authorized for the active task.

### 1. HTTP Probing, Multi-Role Auth & Verification Oracles (7)

| Tool | Attributes | Role |
| --- | --- | --- |
| `http_request` | `scoped`, `proxy_profile`, `node`/`via` | Scoped HTTP/HTTPS client recording `traffic` with `identity_role` attribution and redirect re-checks. |
| `traffic_replay_matrix` | `scoped`, `proxy_profile` | Replays a request across multiple named `identities` + `unauth` in one call and renders a differential status/size/body table. |
| `run_oracle` | `scoped`, `deterministic` | Runs live `bola-diff`, `unauth-exposure`, or `auth-boundary` verification with `nc-<16hex>` negative controls and seals trusted receipts. |
| `traffic_search` | `read-only`, `parallel-safe` | Searches captured gateway HTTP request/response history by host, path, status, role, or header/body substring. |
| `WebFetch` | `read-only`, `parallel-safe`, `proxy_profile` | Scoped URL fetcher converting documentation/specs/pages into bounded clean text. |
| `upsert_identity` | `workspace` | Registers or updates a named test role (`admin`, `tenant_b`, cookies/headers) in `identities`. |
| `list_identities` | `read-only`, `parallel-safe` | Lists enrolled role names and header keys (secret values masked). |

### 2. World Graph, Recon Distillation, Findings & Proof (18)

| Tool | Attributes | Role |
| --- | --- | --- |
| `sync_recon` | `distiller` | Ingests scanner outputs (`subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, `nuclei`) and `openapi_json` (OpenAPI 3 / Swagger 2) into `assets`. |
| `insert_assets` / `list_assets` / `list_untested_assets` | `list_*` are `read-only`, `parallel-safe` | Upsert structured hosts/endpoints or query mapped assets and uncovered `Endpoint × Role` matrix cells. |
| `record_graph_edge` / `record_fact` / `memory_note` | `workspace` | Persist directional topology relationships, factual observations, and durable engagement notes across `/compact`. |
| `propose_hypothesis` / `update_hypothesis` / `list_hypotheses` | `list_*` is `read-only` | Create acyclic `depends_on` hypothesis DAG nodes and update branch verdicts. |
| `attack_paths` | `read-only`, `parallel-safe` | Computes multi-hop attack chains with live `EvidenceGrade` (`evidence_backed` vs `possible`). |
| `report_finding` / `list_findings` | `candidate-default` | Records vulnerability candidates (never auto-verified from prose) or queries task findings. |
| `record_evidence` / `record_retest` / `read_artifact_slice` | `read_artifact_slice` is `read-only` | Links gateway traffic/artifacts (`TrustTarget`) or notes (`TrustAgent`), logs retests, and reads cold archived blobs by offset. |
| `manage_criteria` / `goal_met` | `workspace` | Tracks engagement completion criteria and signals verified goal completion. |

### 3. Persistent Shells, Listeners & Controlled Browser (12)

| Tool | Attributes | Role |
| --- | --- | --- |
| `Bash` | `destructive`, `proxy_profile`, `node`/`via` | Executes shell commands with task-scoped loopback proxy env injection and `~/.pwnterm` host guard. |
| `session_open` / `session_send` / `session_read` / `session_resize` / `session_close` / `session_list` / `session_attach_info` | `list`/`attach_info` `read-only` | Persistent interactive PTY / `tmux` sessions surviving across turns (SSH, database CLIs, REPLs). |
| `listener_open` / `listener_list` / `listener_close` | `list` `read-only` | Scoped callback and OOB verification listeners. |
| `browser` / `browser_agent` | `scoped`, `proxy_profile`, `node`/`via` | Native Go CDP Chrome workbench (25+ actions, persistent profiles, `HttpOnly` cookies, HAR, Web takeover) and high-level browser sub-agent. |

### 4. Engagement Policy, Sub-Agents, C2 Broker, Plugin Approval & Host Files (30)

| Group | Tools | Notes |
| --- | --- | --- |
| **Engagement & Runtime Setup (4)** | `configure_engagement`, `configure_runtime`, `add_task_scope`, `propose_roe` | Powers conversational configuration (`pwnterm-settings`); security policy mutations still require live interactive operator confirmation. |
| **Sub-Agents & Orchestration (8)** | `Agent`, `TaskList`, `TaskGet`, `TaskKill`, `search_worker_traces`, `TodoWrite`, `EnterPlanMode`, `ExitPlanMode` | Context-isolated sub-agent delegation, background job control, redacted cross-worker trace search, and read-only planning mode. |
| **Progressive Discovery & UX (3)** | `Skill`, ` tool_catalog` (`read-only`), `AskUserQuestion` (`read-only`) | Loads `bughunt-*` / `plugin:*` playbooks on demand, queries read-only catalog metadata, and asks structured operator clarifications (`ToolSearch` is injected automatically by the query engine whenever deferred tools exist). |
| **Plugin Discovery & Approval (2)** | `plugin_search` (`read-only`, resident, main+sub-agents); `plugin_install` (**live per-call operator approval**, main only, `ToolSearch`-deferred) | Agent can search real bundled plugins and propose a bundled install; every install requires a live `y` (`--yes`/bypass/non-interactive/sub-agent/plan deny); model never supplies secrets. |
| **C2 Broker (`pwnterm-c2/1`) (6)** | `c2_list_sessions`, `c2_list_listeners`, `c2_list_operations`, `c2_task_output` (`read-only`); `c2_task_execute`, `c2_task_stop` (**per-call live approval**) | Fixed narrow C2 surface active only when a signed `c2-adapter` plugin is installed, enabled, and granted to the bound task. |
| **Workspace Files & Search (7)** | `Read`, `Glob`, `Grep` (`read-only`, `parallel-safe`); `Write`, `Edit`, `MultiEdit` (`destructive`) | Local codebase/report inspection and editing (`~/.pwnterm` and host credential dirs hard-blocked). |

## Release Milestones Summary (`v2.0` → `v3.5.1`)

- **`v3.5.1`**: Real plugin UX (demo-first removed) — bundled catalog/add/setup for real C2 (Caldera/Sliver) with endpoint validation + local-key signing, 0600 operator `plugin-env` secret store (hidden prompts, env refs only, never logged), `plugin secret` tools, `inspect`/`doctor` readiness, and agent `plugin_search` + live-operator-approved `plugin_install` (one-shot ticket, RoE/taint, secrets never model-supplied); hidden internal test adapters are not user-installable.
- **`v3.5.0`**: One-step `plugin use [--dry-run]`, built-in Ed25519 `keygen`/`sign`/`pack` (`.pwnterm-plugin` single-file bundles), `plugin inspect` & `plugin doctor`, and TUI `/plugin` completion.
- **`v3.4.0`**: Mandatory OS kernel sandboxing (`LaunchModeSandboxedBinary`) for third-party binary plugins via macOS Seatbelt (`sandbox-exec`) and Linux `bubblewrap` (`bwrap`).
- **`v3.3.0`**: First-party immutable plugin registry (`pwnterm-plugin.json` v1, `plugin-lock.json`), read-only MCP plugin launcher (`mcp__<id>__<tool>`), `pwnterm-c2/1` NDJSON broker (Caldera, Sliver, Mock), and Codex-style proxy-aware `/update`.
- **`v3.2.0`**: Server Truth (`candidate` vs `verified` vs `control`), live deterministic HTTP oracles (`bola-diff`, `unauth-exposure`, `auth-boundary`), token-free Proof Capsule v1 (`proof export|replay`), 11 MIT `bughunt-*` playbooks, OpenAPI `Endpoint × Role` coverage + `native_score.py`, acyclic hypothesis `depends_on` DAG, wildcard Target Gate, redacted `worker_traces`, `standard`/`executive`/`technical` report templates, and named per-task `ProxyProfiles`.
- **`v3.0.0` – `v3.1.0`**: Native Go CDP Controlled Browser (`browser` & `browser_agent`), named `0700` profiles, multi-tab & `HttpOnly` cookies, Web UI 5-minute human takeover lease, annotations, 500-event timeline, local 300-frame JPEG screencast player, remote drone browser parity + `TrafficBuffer`, and native CNY task cost caps.
- **`v2.0.0` – `v2.2.0`**: SQLite World Graph & crash-safe `resume`, socket-level Egress Scope Gateway & proxy kill-switch, `/remote` Web Workspace, zero-key `pwnterm drone` / `hub` multi-node fleet (`node` + `via` + `relay_audit`), and the Kestrel matched-harness benchmark lab.
