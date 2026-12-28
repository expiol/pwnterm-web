# What is PwnTerm?

PwnTerm (`v3.9.1`, MIT) is an open-source, single-binary security assessment and red-team agent for your terminal. It pairs 20+ LLM providers with a deterministic Go runtime built for authorized penetration testing, API authorization and race audits, modern web apps, and multi-hop infrastructure engagements.

> [!IMPORTANT]
> Coding agents optimize for local file edits: they lose discovered hosts on compaction, drown in scanner stdout, leak real IPs when proxies drop, and report unverified prose as vulnerabilities. PwnTerm solves each at the runtime layer with SQLite attack memory, progressive tool loading, socket-level scope/proxy gates, and 7 live verification oracles.

## Documentation Map

:::cards
- [START HERE] [Install & First Engagement](/docs/install-and-first-task/) :: Install the static binary, configure any model or proxy, and run a scoped assessment in 5 minutes.
- [START HERE] [How It Works](/docs/how-it-works/) :: Explore the 4-phase loop and 3-layer progressive capability growth (83 tools, 40 CLI adapters, 5 plugins).
- [CORE ARCHITECTURE] [System Architecture & World Graph](/docs/architecture/) :: Inspect hybrid SQLite Schema v22 + `~/.pwnterm/engagements/<PWN-N>/` JSONL/asciinema storage, FTS5 traffic search, and 4-zone attack topology.
- [CORE ARCHITECTURE] [RoE, Target Gate & Proxy Profiles](/docs/egress-and-proxies/) :: Enforce socket-level scope boundaries, wildcard gates, scope-drift alerts, and fail-closed proxy profiles.
- [CORE ARCHITECTURE] [7 Oracles, Review & Proof Capsules](/docs/verification-and-proof/) :: Verify findings with 7 live Go oracles, run `pwnterm review` / `pwnterm gate`, and replay Proof Capsules.
- [CORE ARCHITECTURE] [15 Playbooks, OPSEC Tradecraft & Coverage](/docs/playbooks-and-coverage/) :: Enforce two-layer OPSEC tradecraft (`pwnterm-tradecraft`), trigger-load 15 bug-hunt playbooks, and track role coverage.
- [WORKBENCHES & FLEET] [Controlled Browser Workbench](/docs/browser-workbench/) :: Drive scope-routed Chrome with zero-MITM CDP HTTPS traffic capture, cookie sync, and Web takeover.
- [WORKBENCHES & FLEET] [/remote Workspace & Zero-Key Fleet](/docs/remote-and-fleet/) :: Coordinate local sessions, VPS nodes, and SSH zero-port jumpboxes without exposing API keys.
- [PLUGINS & SANDBOX] [Plugin Platform & OS Sandbox](/docs/plugins-overview/) :: Configure Caldera/Sliver C2, read-only MCP, and signed binaries inside Seatbelt or `bubblewrap`.
- [REFERENCE] [Appendices: Config, CLI & 83 Tools](/docs/reference-commands-and-tools/) :: Full dictionary of `~/.pwnterm` paths, `config.json`, 26 CLI subcommands, and all 83 built-in tools.
:::

## Core Concepts

| Concept | Role in PwnTerm | Entrypoint |
| --- | --- | --- |
| **Task (`PWN-N`)** | Engagement boundary binding scope, RoE, proxy profile, identities, findings, and CNY/USD budgets. | `/task`, `pwnterm task` |
| **World Graph (`v21`)** | WAL SQLite attack memory (`assets`, `identities`, `traffic_fts`, `oast_*`, `request_mutators`, `findings`). | `~/.pwnterm/platform.db` |
| **Progressive Arsenal** | 15 resident tools expand via `ToolSearch` (83 built-ins), `[y/N]` `tool_install` (40 CLI adapters), and `plugin_install`. | `ToolSearch`, `pwnterm tools` |
| **RoE & Egress Gateway** | Versioned SHA-256 scope policy, wildcard Target Gate, scope-drift detection, and fail-closed proxy routing. | `/roe`, `/targets`, `/proxy` |
| **7 Live Oracles & Review** | Non-LLM Go verifiers (`bola-diff`, `bfla-write`, `unauth-exposure`, `auth-boundary`, `oast-callback`, `boolean-diff`, `timing-diff`) + `pwnterm review`. | `run_oracle`, `pwnterm review` |
| **Proof Capsule (`v1`)** | Token-free, SHA-256-sealed regression artifact (including signed `request_mutator` replay) for CI patch gates. | `pwnterm proof export\|replay` |
| **Zero-MITM Browser** | Gateway-bound Go CDP Chrome capturing HTTPS exchanges directly into `platform.db` without custom CAs. | `browser`, `identity_session` |
| **Zero-Key Fleet** | Stateless `pwnterm drone` workers supervised over zero-port SSH `--stdio` or pinned TLS 1.3 without API keys. | `/remote`, `pwnterm node\|hub` |

## Subsystem Landmarks

### 01. Quick Start & Conversational CLI {#quickstart}

Install with `curl -fsSL https://pwnterm.sh/install.sh | sh` (macOS/Linux) or `irm https://pwnterm.sh/install.ps1 | iex` (Windows) and run `pwnterm`. First launch guides model and proxy setup; pass `--readonly` or `--disallow-tools` anytime for physical read-only boundaries. See [Install & First Engagement](/docs/install-and-first-task/) and [Everyday Use](/docs/everyday-use/).

### 02. World Graph & Compaction-Proof Memory {#architecture}

All state lives in `~/.pwnterm/platform.db` (Schema v21, `0600`), indexing HTTP traffic with FTS5 `trigram` (`traffic_fts`) and CAS binary spill while distilling scanner outputs out of context. On `/compact`, live relational state rehydrates automatically. See [System Architecture & SQLite World Graph](/docs/architecture/).

### 03. Scope Enforcement, Target Gate & Proxy Profiles {#egress}

Every HTTP/raw/WS/race probe, shell proxy listener, PTY session, and Chrome tab dials through the socket-level Egress Gateway. Wildcard discoveries pause in Target Gate, repeated blocks trigger sliding-window scope-drift alerts, and named `proxyProfiles` isolate per-task tunnels fail-closed. See [RoE, Target Gate & Proxy Profiles](/docs/egress-and-proxies/).

### 04. Server Truth, 7 Oracles & Proof Capsules {#verification}

`report_finding` creates `candidate` leads only. Findings become `verified` via operator confirmation or 7 live Go oracles with `nc-<16hex>` negative controls, cross-checked by deterministic `pwnterm review` skepticism rules, and exported as token-free `pwnterm.proof-capsule/1` artifacts. See [Server Truth, 7 Live Oracles, Review & Proof Capsules](/docs/verification-and-proof/).

### 05. Tactical Playbooks, Route Diffing & Coverage {#playbooks}

Fifteen MIT bug-hunt playbooks (`bughunt-bola` through `bughunt-ad-adcs`, `bughunt-cloud-iam`, and `bughunt-privesc-linux`) plus the built-in default **`pwnterm-tradecraft`** operational OPSEC skill pair with `sync_recon` (OpenAPI/GraphQL/gRPC), `js_recon`, `code_route_recon`, `openapi_diff`, and an automatic `(method, path_template) × role` coverage matrix. See [15 Bug-Hunt Playbooks, Default OPSEC Tradecraft & Coverage](/docs/playbooks-and-coverage/).

### 06. Controlled Browser & Zero-MITM HTTPS Capture {#browser-fleet}

`browser` and `browser_agent` launch isolated Chrome profiles routed strictly through the Egress Gateway, capturing scoped HTTP/HTTPS exchanges and wire headers directly via CDP into `platform.db`, syncing RFC-6265 cookies into `identity_session`, and supporting 5-minute Web takeover leases. See [Controlled Browser Workbench](/docs/browser-workbench/).

### 07. Zero-Key Distributed Fleet (`/remote`, `hub`, `drone`) {#fleet}

PwnTerm opens zero ports by default. Opting into `/remote` or `pwnterm hub` enables a Kanban board, Proof Vault, Split-Pin live CLI, and two-hop pivoting (`node` + `via`) over zero-key drones. See [Web Workspace (/remote) & Zero-Key Distributed Fleet](/docs/remote-and-fleet/) and [Hypothesis DAG & Sub-Agents](/docs/orchestration-and-subagents/).

### 08. Bundled Plugins, Real C2 & OS Kernel Sandbox {#plugins}

Five bundled first-party plugins (`c2-caldera`, `c2-sliver`, `mcp-cve-kb`, `playbook-authz-review`, `report-executive-brief`) pair with a `0600` `plugin-env` secret store, `plugin_search`, and live-operator-approved `[y/N]` `plugin_install`. Third-party binaries run strictly inside macOS Seatbelt or Linux `bubblewrap`. See [Plugin Platform Overview](/docs/plugins-overview/), [Authoring Plugins](/docs/plugins-authoring/), and [OS Kernel Sandbox](/docs/os-sandbox/).

### 09. Host Hardening & Benchmarks {#security}

Target output passes through ANSI stripping and untrusted taint fences, `~/.pwnterm` is blocked at the permission gate, and accuracy is continuously graded against the Kestrel SQLite scorer and TSecBench v2. See [Host Hardening & Benchmarks](/docs/security-and-eval/).
