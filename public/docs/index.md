# PwnTerm v3.5.0 Technical Documentation

> Architecture and operator reference for PwnTerm: persistent SQLite attack-graph memory, socket-level scope and proxy kill-switches, deterministic verification oracles, controlled Chrome sessions, zero-key remote drones, and OS-sandboxed plugins.

- Version: 3.5.0
- Canonical: https://pwnterm.sh/docs/
- Chinese version: https://pwnterm.sh/zh/docs/
- Repository: https://github.com/expiol/pwnterm

## 01. Quick Start & CLI Reference {#quickstart}

PwnTerm ships as a single static Go binary (`CGO_ENABLED=0`) for macOS, Linux, and Windows.

```sh
# macOS / Linux
curl -fsSL https://pwnterm.sh/install.sh | sh

# Windows (PowerShell)
irm https://pwnterm.sh/install.ps1 | iex

# Homebrew / npm / Go
brew tap expiol/tap && brew install pwnterm
npm install -g pwnterm
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

Run `pwnterm` to enter the interactive terminal UI. Key subcommands and slash commands:

- `pwnterm` / `pwnterm resume --last` — launch interactive TUI or resume a checkpointed engagement (`--task PWN-1`).
- `pwnterm -p "..."` — non-interactive one-shot execution (`--json`, `--roe`, `--proxy`).
- `pwnterm proof export` / `pwnterm proof replay` — export and replay token-free Proof Capsules; `pwnterm verify-bundle <zip>` verifies evidence bundles offline.
- `pwnterm plugin <subcmd>` — plugin lifecycle (`examples`, `demo`, `use`, `inspect`, `doctor`, `pack`, `keygen`, `sign`, `verify`).
- `pwnterm drone` / `pwnterm hub` — zero-key remote worker node or TLS 1.3 multi-machine fleet hub.
- `/model`, `/proxy`, `/browser`, `/plugin`, `/remote`, `/compact`, `/export`, `/update` — interactive runtime controls.

## 02. World Graph & Compaction-Proof Memory {#architecture}

Every engagement writes into `~/.pwnterm/state/pwnterm.db` (pure-Go WAL SQLite, `0600` permissions) plus content-addressed blobs under `~/.pwnterm/blobs/sha256/`.

- **Structured Attack Graph:** Hosts, routes, services, role credentials, hypotheses, negative controls, evidence pairs, and findings live in typed SQLite tables rather than transient chat history.
- **Scanner Output Distillation:** Raw output from `subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, and `nuclei` is archived to cold storage by SHA-256 while structured asset deltas update the graph and keep the model context lean.
- **Rehydrating `/compact`:** Before context compaction trims older turns, PwnTerm flushes durable facts and re-injects an engagement snapshot (scope, proxy lock, mapped endpoints, role identities, verified findings, and dead ends) so explored paths are never repeated.

## 03. Scope Enforcement, Target Gate & Named Proxy Profiles {#egress}

PwnTerm enforces network boundaries at the Go socket and process dialer layer instead of relying on shell environment variables:

- **RoE & Target Gate:** Allowed hosts/CIDRs, excluded paths (such as `!/admin/delete`), and rate limits are checked on every HTTP request, redirect hop, DNS resolution, browser tab navigation, and plugin call. Unscoped targets trigger an interactive Target Gate approval (`[1] Allow scope`, `[2] Allow + route via proxy`, `[3] Deny`).
- **Named Proxy Profiles (`/proxy`):** Define named profiles (`burp`, `corp-jump`, `wireguard-exit`) with `http`, `https`, `socks5`, or `socks5h` upstreams, authentication, custom CA bundles, and per-task bindings (`--proxy-llm` optionally pins model API traffic too).
- **Fail-Closed Kill-Switch:** If a pinned proxy drops or fails health checks, active sockets close immediately, direct egress locks fail-closed, and fallback to the host IP is blocked.

## 04. Server Truth, Live Oracles & Proof Capsules {#verification}

PwnTerm separates model hypotheses from verified findings:

1. **Candidate (`candidate`):** Model-proposed anomalies or single-request observations land in a candidate queue (`finding_candidates`) and do not inflate confirmed finding counts.
2. **Negative Control (`control`):** Properly enforced `401/403` responses, tenant filters, and ownership checks are recorded as verified controls (`security_controls`) rather than false positives.
3. **Oracle-Verified Finding (`verified`):** Deterministic Go verification oracles (`authz_diff`, `idor_object_probe`, `oob_canary`, `reflection_context`, `state_transition`) replay positive, baseline, and control requests against the live target. Only reproducible behavioral differentials promote a candidate to a confirmed finding and seal a **Proof Capsule** (SHA-256 digest, role-only redacted requests, and `pwnterm proof replay` / `pwnterm verify-bundle` support).

## 05. Tactical Playbooks & OpenAPI Coverage Matrix {#playbooks}

- **11 Built-in Bug-Hunt Playbooks:** Progressive-disclosure tactical workflows covering BOLA/BFLA authorization matrices, IDOR & GraphQL object graphs, JWT/OIDC/session flaws, multi-step race conditions, SSRF & cloud metadata checks, business-logic state bypasses, mass assignment, file upload/parser chains, XSS/CSP DOM validation, path traversal, and API pagination/export leaks.
- **Route × Role Coverage Ledger:** Ingests OpenAPI/Swagger specs, HAR traffic, and crawled routes into an `endpoint × role × test-class` matrix so untested combinations stay visible across compactions.

## 06. Controlled Browser Workbench {#browser-fleet}

Built-in pure-Go Chrome DevTools Protocol (CDP) controller for modern SPAs, SSO/MFA logins, and DOM-level verification:

- **Headless or Attach Mode:** Launch an isolated Chrome profile pre-bound to the task's proxy profile and Target Gate, or attach to an authenticated operator browser tab (`--cdp-url`) to sync cookies/tokens directly into named `auth_matrix` roles.
- **DOM & Network Evidence:** Inspect live accessibility trees, storage state, console errors, XHR/fetch pairs, and screenshots sealed directly into Proof Capsules, with remote live-frame streaming and takeover in `/remote`.

## 07. Zero-Key Distributed Fleet (`/remote`, `hub`, `drone`) {#fleet}

Coordinate local workstations, cloud VPS nodes, and internal SSH jumpboxes from one encrypted workspace without placing LLM API keys on untrusted edge boxes:

- **Coordinator + Zero-Key Drones:** Model credentials stay exclusively on your primary machine. Edge nodes run `pwnterm drone` (outbound TLS 1.3 + SHA-256 cert fingerprint pinning or zero-open-port SSH stdio stdio tunneling) and execute only scoped tool calls.
- **Unified Web Console (`/remote`):** Opt-in local or remote workspace featuring the `PWN-1..N` Kanban board, interactive asset map, HTTP proof vault, live CLI streaming, remote browser takeover, and `[y/N/a]` approval sync.

## 08. Signed Plugins & OS Kernel Sandbox (`v3.5`) {#plugins}

Extend PwnTerm with JSON-over-stdio adapters, HTTP/SSE services, MCP servers, C2 bridges, or custom binaries under strict capability isolation:

- **Ed25519 Signing & Per-Task Allowlists:** Pack single-file `.pwnterm-plugin` bundles (`pwnterm plugin keygen` / `pack`), verify against a local trust store and `plugins.lock.json`, and enable plugins per engagement (`--task PWN-1`) rather than globally.
- **OS Kernel Sandboxing:** Declared capabilities (`network: none|proxy-only|scoped`, filesystem paths, env allowlist, wall-clock timeout) compile into native **macOS Seatbelt** (`sandbox-exec` SBPL) or **Linux `bubblewrap`** (`bwrap --unshare-net` + namespace isolation) policies, forcing plugin traffic through the task's Target Gate and proxy kill-switch.

## 09. Target Isolation, Host Hardening & Evaluation {#security}

- **Prompt-Injection & Terminal Sanitization:** Dangerous ANSI/OSC escape sequences are stripped before rendering, and untrusted target responses carry taint boundaries so target payloads cannot hijack playbook execution or read host secrets.
- **Host Credential & Runtime Guards:** File, search, shell, and PTY tools block access to host credential stores (`~/.ssh`, cloud keys) and the `~/.pwnterm` runtime state directory.
- **Kestrel Benchmark Lab:** Ships a deterministic multi-tenant authorization benchmark (`scripts/eval/kestrel_lab.py` & `native_score.py`) scoring native SQLite oracle-verified findings, recorded negative controls, and zero out-of-scope packets.

For authorized security testing only.
