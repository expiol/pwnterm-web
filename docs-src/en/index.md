# What is PwnTerm?

PwnTerm is an open-source, single-binary security assessment and red-team runtime for your terminal (`v3.5.1`, MIT License). It connects 20+ large language model providers to a deterministic Go execution engine designed specifically for authorized penetration testing, API authorization audits, modern web application testing, and multi-machine infrastructure assessments.

> [!IMPORTANT]
> General coding agents (Claude Code, Codex, Pi, Cursor) optimize for editing local source files and reading Git diffs. When used for security assessments, they lose discovered hosts during context compaction, leak operator IPs if a proxy drops, drown in raw scanner output, and frequently report unverified model hypotheses as confirmed vulnerabilities. PwnTerm solves each of those failure modes at the runtime layer.

## Documentation Map

Explore the 18-chapter operator and architecture manual below:

:::cards
- [START HERE] [Install & First Engagement](/docs/install-and-first-task/) :: Install the static binary, configure any model or proxy, and run your first scoped assessment in 5 minutes.
- [START HERE] [How It Works](/docs/how-it-works/) :: Walk through the 4-phase loop, provider prompt postures, workflow modes, and deferred tool loading.
- [CORE ARCHITECTURE] [System Architecture & World Graph](/docs/architecture/) :: Inspect the Go package layout, SQLite v19 tables, scanner distillers, and compaction rehydration.
- [CORE ARCHITECTURE] [RoE, Target Gate & Proxy Profiles](/docs/egress-and-proxies/) :: Enforce socket-level scope boundaries, wildcard host gates, and fail-closed named proxy routes.
- [CORE ARCHITECTURE] [Server Truth, Oracles & Proof Capsules](/docs/verification-and-proof/) :: Separate candidate leads from oracle-verified findings and replay token-free Proof Capsules.
- [CORE ARCHITECTURE] [11 Playbooks & Coverage Matrix](/docs/playbooks-and-coverage/) :: Trigger-load 11 tactical bug-hunt playbooks and track OpenAPI endpoint × role coverage.
- [WORKBENCHES & FLEET] [Controlled Browser Workbench](/docs/browser-workbench/) :: Drive scope-routed Chrome sessions with persistent profiles, screencast replay, and Web human takeover.
- [WORKBENCHES & FLEET] [/remote Workspace & Zero-Key Fleet](/docs/remote-and-fleet/) :: Orchestrate local boxes, cloud VPS nodes, and SSH zero-port jumpboxes without exposing API keys.
- [PLUGINS & SANDBOX] [Plugin Platform & OS Sandbox](/docs/plugins-overview/) :: Set up real C2 (Caldera/Sliver) with a 0600 secret store, add bundled MCP/playbook packs, and let the agent search + propose installs under live operator approval.
- [REFERENCE] [Appendices: Config, CLI & 67 Tools](/docs/reference-commands-and-tools/) :: Complete dictionary of ~/.pwnterm paths, config.json, RoE schemas, CLI flags, and all 67 agent tools.
:::

## Core Concepts at a Glance

| Concept | Role in PwnTerm | Storage / Entrypoint |
| --- | --- | --- |
| **Task (`PWN-N`)** | Top-level engagement unit binding target scope, Rules of Engagement, proxy policy, identities, assets, findings, and cost budgets. | `platform.db` (`tasks`), `/task`, `pwnterm task` |
| **World Graph** | Relational attack memory storing hosts, endpoints, services, credentials, hypotheses, controls, evidence, and graph edges across compaction. | `~/.pwnterm/platform.db` (WAL SQLite, `0600`) |
| **Rules of Engagement (RoE)** | Immutable, versioned, SHA-256-hashed policy governing allowed CIDRs/hosts, excluded paths, ports, rate limits, time windows, and emergency stop. | `/roe`, `--roe <file>`, `egress.Gateway` |
| **Target Gate** | Operator approval barrier that holds newly discovered hosts inside wildcard scopes (`*.acme.test`) until explicitly approved or sticky-denied. | `/targets`, `pwnterm target list\|approve\|deny` |
| **Proxy Profiles** | Operator-defined named HTTP/SOCKS5 routes (`burp`, `corp-jump`) bound per task or per tool call with independent fail-closed circuits. | `config.json` (`proxyProfiles`), `/proxy` |
| **Verification Oracles** | Built-in non-LLM Go HTTP verifiers (`bola-diff`, `unauth-exposure`, `auth-boundary`) with random negative controls against soft-200 SPAs. | `run_oracle`, `internal/verify` |
| **Proof Capsule (`v1`)** | Token-free, SHA-256-sealed JSON artifact (`pcap_<24hex>`) capturing positive + negative-control probes for deterministic post-patch regression replay. | `pwnterm proof export`, `pwnterm proof replay` |
| **Controlled Browser** | Native Go CDP Chrome controller routed strictly through the Egress Scope Gateway with named profiles, HAR capture, and Web UI human takeover. | `browser`, `browser_agent`, `/remote` |
| **Zero-Key Drone** | Stateless remote worker (`pwnterm drone`) holding zero LLM API keys and zero databases, supervised over zero-port SSH `--stdio` or pinned TLS 1.3. | `pwnterm drone`, `pwnterm node`, `pwnterm hub` |
| **Plugin & OS Sandbox** | Signed, hash-pinned content packs and read-only MCP / approval-gated C2 adapters confined inside macOS Seatbelt or Linux `bubblewrap`. | `pwnterm plugin`, `/plugin`, `plugin-lock.json` |

## Comparison with Coding Harnesses & Legacy Scanners

| Dimension | Coding Agents (`Claude Code`, `Codex`, `Pi`) | Legacy Automated Scanners (`Nuclei`, `ZAP`) | **PwnTerm (`v3.5.1`)** |
| --- | --- | --- | --- |
| **Primary State Model** | Unstructured chat transcript + local Git worktree | Flat scan output files (JSONL / XML) | **Transactional SQLite World Graph + content-addressed SHA-256 blob store** |
| **Context Compaction** | Summarizes prose; forgets tested routes, role tokens, and dead ends | N/A (no multi-turn reasoning) | **Flushes structured facts first and re-injects engagement snapshot after `/compact`** |
| **Scope & IP Protection** | Per-command `HTTP_PROXY` env vars; subprocesses bypass or fall back to real IP | Target list flag; no interactive wildcard gate | **Socket-level Egress Gateway + Target Gate + fail-closed Proxy Kill-Switch** |
| **Authorization Testing** | Ad-hoc `curl` loops written from scratch each turn | Signature templates blind to business roles | **Named `identities` store + one-call `traffic_replay_matrix` + `bola-diff` oracle** |
| **Finding Authority** | Model prose claims ("I found a critical IDOR") | Uncontextualized template match (high soft-200 FP rate) | **Server Truth split: `candidate` vs `control` vs `verified` (live oracle + negative control)** |
| **Modern Web / SSO** | External Playwright MCP outside proxy/scope rules | Headless crawler breaking on MFA | **Gateway-bound Go CDP Controlled Browser + 5-min Web UI human takeover lease** |
| **Multi-Machine Pivoting** | Requires copying `.env` / API keys onto remote SSH boxes | Manual `proxychains` setup per tool | **Coordinator holds keys; stateless `pwnterm drone` runs via SSH `--stdio` or TLS-pinned WSS** |
| **Extensibility Safety** | Arbitrary host shell scripts & unrestricted MCP servers | Template YAML DSL | **Ed25519-signed `.pwnterm-plugin` bundles + per-task grants + Seatbelt / `bubblewrap` kernel sandbox** |

## Subsystem Landmarks

The sections below summarize each architectural pillar and link directly to its dedicated technical chapter (preserving anchor compatibility with CLI help and repository badges).

### 01. Quick Start & Conversational CLI {#quickstart}

Install PwnTerm with a single command (`curl -fsSL https://pwnterm.sh/install.sh | sh` on macOS/Linux or `irm https://pwnterm.sh/install.ps1 | iex` on Windows) and run `pwnterm`. On first launch, an interactive terminal wizard configures your preferred model provider and optional egress proxy. Read the full walkthrough in [Install & First Engagement](/docs/install-and-first-task/) and [Everyday Use](/docs/everyday-use/).

### 02. World Graph & Compaction-Proof Memory {#architecture}

All durable state lives under `~/.pwnterm/` (`0700`), anchored by `platform.db` (pure-Go WAL SQLite, `0600`). Scanner output from `subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, and `nuclei` is automatically distilled into typed `assets` while raw output streams are archived out-of-context. Dive into the schema and compaction lifecycle in [System Architecture & SQLite World Graph](/docs/architecture/).

### 03. Scope Enforcement, Target Gate & Proxy Profiles {#egress}

Every HTTP probe, replay matrix, `WebFetch`, `Bash` proxy listener, persistent PTY session, and controlled browser tab dials through `internal/egress`. Out-of-scope targets and cloud metadata IPs are rejected before connection, wildcard discoveries queue in Target Gate, and named v3.2 `proxyProfiles` isolate per-task tunnels with zero direct-egress fallback. See [RoE, Target Gate & Proxy Profiles](/docs/egress-and-proxies/).

### 04. Server Truth, Live Oracles & Proof Capsules {#verification}

`report_finding` records model claims as `candidate` leads by default. Findings promote to `verified` authority only when backed by an explicit operator check (`pwnterm evidence verify`) or a built-in deterministic oracle (`bola-diff`, `unauth-exposure`) that passes a live `nc-<16hex>` negative control. Verified findings export into credential-free `pwnterm.proof-capsule/1` files for one-command regression testing (`pwnterm proof replay`). Details in [Server Truth, Deterministic Oracles & Proof Capsules](/docs/verification-and-proof/).

### 05. Tactical Playbooks & OpenAPI Coverage Matrix {#playbooks}

PwnTerm ships 11 MIT-licensed vulnerability playbooks (`bughunt-bola` through `bughunt-llm`) that stay out of resident context (≤500-token idle footprint) until triggered by recon evidence or task intent, alongside an automatic `(method, path_template) × role` coverage ledger seeded from OpenAPI 3 / Swagger 2 specs. See [11 Bug-Hunt Playbooks & Endpoint×Role Coverage](/docs/playbooks-and-coverage/).

### 06. Controlled Browser Workbench {#browser-fleet}

The built-in `browser` and `browser_agent` tools launch isolated Chrome/Chromium instances forced through the task's Egress Scope Gateway (`--proxy-bypass-list=<-loopback>`), supporting persistent `0700` named profiles, `HttpOnly` CDP cookie extraction, HAR/console capture, local JPEG screencast replay, and live Web UI human takeover. See [Controlled Browser Workbench](/docs/browser-workbench/).

### 07. Zero-Key Distributed Fleet (`/remote`, `hub`, `drone`) {#fleet}

PwnTerm opens zero ports by default. Opting into `/remote` or running `pwnterm hub` unlocks a unified Kanban board, asset map, Proof Vault, Split-Pin live CLI, and multi-hop drone orchestration (`node` + `via`) across SSH zero-port and TLS-fingerprint-pinned workers that never touch your LLM API keys. See [Web Workspace (/remote) & Zero-Key Distributed Fleet](/docs/remote-and-fleet/) and [Hypothesis DAG & Sub-Agents](/docs/orchestration-and-subagents/).

### 08. Real C2, MCP & Sandboxed Plugins (`v3.5.1`) {#plugins}

Extend PwnTerm with real Caldera/Sliver C2 adapters, read-only MCP (`mcp__<id>__<tool>`), and playbook/report packs. `pwnterm plugin setup` configures a real endpoint, asks for the API key via hidden prompt, and stores it in the `0600` `~/.pwnterm/plugin-env/` store. The agent can search the catalog (`plugin_search`) and propose a bundled install (`plugin_install`), but every install requires a live operator approval; secrets are never model-supplied. Third-party binary entrypoints require verified signatures and execute only inside macOS Seatbelt or Linux `bubblewrap`. See [Plugin Platform Overview](/docs/plugins-overview/), [Authoring & Packing Plugins](/docs/plugins-authoring/), and [OS Kernel Sandbox](/docs/os-sandbox/).

### 09. Host Hardening & Kestrel Benchmark {#security}

All target responses pass through ANSI/OSC escape sanitization and untrusted taint fencing, while `~/.pwnterm` and host credential stores are blocked at the permission gate across file, search, shell, and PTY tools. Capability is continuously verified against the deterministic multi-tenant Kestrel lab and native SQLite truth scorer (`native_score.py`). See [Host Hardening & Kestrel Benchmark](/docs/security-and-eval/).
