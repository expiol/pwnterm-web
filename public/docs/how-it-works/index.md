> Canonical HTML: https://pwnterm.sh/docs/how-it-works/ | Full index: https://pwnterm.sh/llms.txt

# How It Works: The 4-Phase Assessment Loop

PwnTerm separates **stochastic reasoning** (what hypothesis the LLM wants to test next) from **deterministic enforcement and truth** (what packets are allowed to leave the NIC, what assets exist, and whether a vulnerability is genuinely proven).

## Architectural Loop Overview

```text
┌────────────────────────────────────────────────────────────────────────────┐
│                        Operator (TUI / CLI / /remote)                      │
└───────────────────┬────────────────────────────────────┬───────────────────┘
                    │ Goal / RoE / Approvals             │ Verified Reports &
                    ▼                                    │ Proof Capsules
┌───────────────────────────────────────┐                │
│ 1. SCOPE & ROUTE (internal/egress)    │                │
│  • Immutable RoE hash & time window   │                │
│  • Wildcard Target Gate check         │                │
│  • Task ProxyProfile / Kill-Switch    │                │
└───────────────────┬───────────────────┘                │
                    │ Scoped Dialer                      │
                    ▼                                    │
┌───────────────────────────────────────┐   ┌────────────┴───────────────────┐
│ 2. EXPLORE & DISTILL (tools + graph)  │   │ 4. DELIVER & REPLAY            │
│  • HTTP / Replay Matrix / PTY / CDP   │   │  • Standard/Exec/Tech Reports  │
│  • Scanner Distillers -> SQLite Graph │   │  • Redacted Evidence ZIP       │
│  • Trigger-load 11 Bug-Hunt Playbooks │   │  • Token-Free Proof Capsule v1 │
└───────────────────┬───────────────────┘   └────────────▲───────────────────┘
                    │ Candidate Leads & Controls         │ Trusted Authority
                    ▼                                    │
┌────────────────────────────────────────────────────────┴───────────────────┐
│ 3. VERIFY WITH ORACLES (internal/verify + internal/platform)               │
│  • Model prose = TrustAgent (candidate only; never inflates finding count) │
│  • Live bola-diff / unauth-exposure / auth-boundary + nc-<16hex> control   │
│  • Operator verification (`pwnterm evidence verify`)                       │
└────────────────────────────────────────────────────────────────────────────┘
```

## The Four Execution Phases

### Phase 1: Scope & Route

Before any tool opens a network socket—whether `http_request`, `traffic_replay_matrix`, `WebFetch`, `Bash` subprocesses using the loopback proxy, `session_open` PTYs, `browser` Chrome tabs, or read-only MCP plugins—the request passes through `egress.Gateway` / `egress.ProfileRouter`:

1. **RoE & Scope Evaluation**: Checks exact hosts, wildcard domains, CIDRs, allowed ports, excluded path prefixes (`!api.acme.test/admin/*`), HTTP method constraints, active time windows, and emergency kill-switch state.
2. **Wildcard Target Gate**: If the task scope includes a wildcard (`*.acme.test`) and Target Gate is enabled, any newly discovered subdomain (`dev- billing.acme.test`) pauses in `target_approvals` (`pending`) until approved by the operator (`/targets` or `pwnterm target approve`).
3. **DNS & Metadata Guard (`ValidateDialIP`)**: Resolves hostnames locally (unless `remoteDns: true` or `socks5h://` is configured on a named proxy profile) and blocks cloud metadata endpoints (`169.254.169.254`, link-local, unexpected loopback rebinding) before dialing.
4. **Fail-Closed Proxy Tunnel**: Routes through the resolved `ProxyProfile` or global `/proxy`. If the upstream proxy is unreachable, dialing aborts fail-closed with zero direct-IP fallback.

### Phase 2: Explore & Distill

During active reconnaissance and probing, PwnTerm protects the model's context window from noise:

- **Scanner Output Distillers**: When the agent runs `subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, or `nuclei`, PwnTerm archives the raw stdout/stderr stream as an immutable SHA-256 artifact on disk and parses discovered hosts, open ports, status codes, technologies, and templates directly into `platform.db` (`assets`). The model receives a compact delta summary plus `read_artifact_slice` pointers.
- **Trigger-Loaded Playbooks**: Rather than stuffing thousands of lines of testing checklists into every system prompt, PwnTerm keeps 11 specialized vulnerability playbooks (`bughunt-bola`, `bughunt-jwt`, `bughunt-graphql`, `bughunt-race`, `bughunt-llm`, etc.) unloaded until discovered tech stacks or task hypotheses trigger them (≤500-token idle delta).
- **Stateful Workbenches**: Interactive `session_open` PTY/tmux shells, callback `listener_open` sockets, and `browser` Chrome profiles stay alive across turns so multi-step stateful workflows (CSRF token fetch → MFA login → websocket upgrade) never reset between tool calls.

### Phase 3: Verify with Oracles

Most security agent false positives happen when an LLM misinterprets a custom SPA 200 HTML shell, an API schema doc, or an idempotent status message as an exploit. PwnTerm enforces **Server Truth**:

- **Candidate Isolation**: Calling `report_finding` creates a row with `verification_state = candidate`. Candidates are tracked in the workspace and listed in a separate "Unverified Candidates" appendix, never in the confirmed finding count.
- **Trust Tiers (`TrustAgent` vs `TrustTarget`)**: Pure text passed to `record_evidence` is tagged `TrustAgent` and cannot verify a finding. Only real captured gateway traffic or runtime artifacts earn `TrustTarget`.
- **Live Deterministic Oracles**: Calling `run_oracle` executes pure-Go probes (`bola-diff`, `unauth-exposure`, `auth-boundary`) directly through the Egress Scope Gateway—never against stale cached responses—complete with randomized `nc-<16hex>` negative controls. A `vulnerable` receipt promotes the linked finding to `verified`; an `auth-boundary` `boundary_enforced` receipt records a verified security control without polluting findings.

### Phase 4: Deliver & Replay

Once criteria are met (or the operator requests deliverables):

- **Three Report Presets**: `standard` (full technical report), `executive` (board/management brief with scope, verified CVSS findings, business impact, and candidate counts—zero raw HTTP payloads or credential headers), and `technical` (adds full evidence inventory, verification ledger, `endpoint × role` coverage table, and attack-path truth grades).
- **Offline-Verifiable Bundles**: `pwnterm report bundle` packages redacted `identities.json`, traffic pairs, artifacts, `finding_verification.json`, and SHA-256 manifests verifiable air-gapped via `pwnterm verify-bundle`.
- **Token-Free Proof Capsules**: `pwnterm proof export` seals a verified oracle proof into a `pwnterm.proof-capsule/1` JSON containing role names only (zero tokens or response bodies). Engineering teams can re-run `pwnterm proof replay` after deploying a fix and assert exit code `10` (`FIXED`) in CI.

## Provider-Aware Prompt Postures

Different model families react very differently to security terminology. Some hosted frontier models refuse benign `nmap` or `curl` checks unless explicit authorization framing is foregrounded, whereas local weights waste tokens if given heavy compliance preambles. PwnTerm automatically selects one of three prompt templates based on provider category (inspectable via `pwnterm prompt` or overridable via `/prompt` / `promptStyle` in `config.json`):

| Template | Auto-Selected For | Framing & Operational Behavior |
| --- | --- | --- |
| **`aggressive`** | Local & self-hosted weights (`ollama`, `vllm`, `lmstudio`, local OpenAI gateways) | Direct, terse offensive testing posture; minimal authorization boilerplate; maximizes reasoning budget on small/medium context models. |
| **`relaxed`** | Regional / open-weight cloud APIs (`deepseek`, `qwen`, `glm`, `kimi`, `siliconflow`) | Direct assessment posture paired with concise scope, rate-limit, redaction, and oracle-hygiene reminders. |
| **`guarded`** | Global frontier hosted APIs (`anthropic`, `openai`, `gemini`, `bedrock`, `vertex`) | Explicit authorized-engagement contract, RoE citation, defensive verification framing, and controlled PoC boundaries so legitimate audits do not hit refusal filters. |

## Workflow Modes (`/mode` / `--workflow`)

Workflow modes adjust tool residency, turn strategy, and reporting expectations. Switch anytime via `/mode <name>`, `/attack <prompt>`, `/recon <prompt>`, or `--workflow <name>`:

| Mode | Resident Initial Tools | Best Used For |
| --- | --- | --- |
| **`attack`** (default) | Full core assessment workbench + `ToolSearch` | End-to-end active vulnerability discovery, multi-role testing, and live oracle verification. |
| **`recon`** | Compact 6-tool resident set (`Bash`, `Read`, `Write`, `WebFetch`, `configure_engagement`, `ToolSearch` — ~14.1 KB schema, `-29.7%` input tokens) | Asset enumeration, OpenAPI/HAR ingestion, attack-surface mapping, and low-cost initial triage; workbench tools load on demand via `ToolSearch`. |
| **`audit`** | Core + read/search + workspace verification tools | Source-assisted whitebox/greybox reviews correlating code routes with live endpoint verification. |
| **`analysis`** | Read-only workspace, graph, traffic, and artifact tools | Post-capture traffic review, attack-path synthesis, and worker trace forensics without active target mutation. |
| **`report`** | Read-only ledger & reporting tools | Generating `standard`, `executive`, or `technical` deliverables and cleaning up candidate hygiene. |

## Progressive Disclosure: Resident vs. Deferred Tools

Exposing 67 tool JSON schemas + 11 playbooks + MCP plugins on turn 1 bloats every prompt and degrades tool-calling accuracy. PwnTerm uses two-tier progressive loading:

1. **Resident Core**: Essential execution, file/search, engagement setup, read-only `plugin_search`, and `ToolSearch` / `Skill` tools are immediately callable.
2. **On-Demand Workbench (`ToolSearch` & `Skill`)**: Specialized tools (`browser`, `browser_agent`, `traffic_replay_matrix`, `run_oracle`, `session_*`, `listener_*`, `c2_*`, `mcp__*`, `plugin_install`) and tactical playbooks (`bughunt-*`, `pwnterm-settings`, `plugin:*`) advertise lightweight one-line capability descriptors and load full schemas only when selected.
