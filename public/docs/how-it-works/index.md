> Canonical HTML: https://pwnterm.sh/docs/how-it-works/ | Full index: https://pwnterm.sh/llms.txt

# How It Works: Loop & Progressive Capability

PwnTerm separates **LLM hypothesis generation** from **deterministic Go enforcement**: socket-level scope/proxy routing, relational SQLite memory, and non-LLM verification oracles.

## The 4-Phase Assessment Loop

1. **Scope & Route (`internal/egress`)**: Every tool, PTY shell, Chrome tab, and MCP call checks the versioned RoE hash, wildcard Target Gate (`target_approvals`), DNS/metadata IP guard, sliding-window scope-drift detector, and fail-closed `ProxyProfile` tunnel before opening a socket.
2. **Explore & Distill**: Scanner outputs (`subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, `nuclei`) and API specs (OpenAPI, GraphQL, gRPC) distill into typed SQLite `assets` while raw blobs archive to cold SHA-256 storage; controlled Chrome sessions capture HTTPS traffic directly via CDP without MITM certificates.
3. **Verify with Oracles & Review**: `report_finding` writes `candidate` rows (`FindingCount = 0`). Findings promote to `verified` only via operator confirmation or 7 live Go oracles (`bola-diff`, `bfla-write`, `unauth-exposure`, `auth-boundary`, `oast-callback`, `boolean-diff`, `timing-diff`) backed by `nc-<16hex>` negative controls, audited offline by `pwnterm review`.
4. **Deliver & Replay**: Export `standard`, `executive`, or `technical` reports, offline-verifiable ZIP bundles (`pwnterm verify-bundle`), and token-free `pwnterm.proof-capsule/1` regression proofs (`pwnterm proof replay`).

## 3-Layer Progressive Capability Growth

Mounting dozens of schemas on turn 1 wastes context and degrades tool accuracy. PwnTerm boots with a **lean 15-tool resident core** and expands on demand across three layers:

| Layer | Inventory | Discovery & Activation |
| --- | --- | --- |
| **1. Built-In Native Primitives** | **80 compiled-in tools** (15 resident + 65 deferred) | Loaded instantaneously via `ToolSearch`: protocol/race (`http_request`, `raw_http_request`, `http_race_probe`, `request_mutator`, `ws_probe`, `oast_allocate`/`oast_poll`), auth/BOLA (`upsert_identity`, `identity_session`, `traffic_replay_matrix`, `id_flow_graph`, `run_oracle`), recon/SAST-to-DAST (`js_recon`, `openapi_diff`, `code_route_recon`, `vuln_intel`, `sync_recon`), persistent PTYs, and zero-MITM `browser`. |
| **2. Embedded CLI Tool Adapters** | **40 red-team CLI adapters** (`nuclei`, `ffuf`, `nmap`, `sqlmap`, `subfinder`, ...) | Host binary probing (`Catalog (* = on PATH)` across `PATH`, `$GOBIN`, `~/go/bin`, `~/.local/bin`, `~/.cargo/bin`, Homebrew) caches ready tools upfront. Missing tools/guides are inspected via `tool_catalog` and proposed via `tool_install` (`brew`/`apt`/`go`/`pipx`/`cargo` + `SKILL.md`) under live `[y/N]` operator approval. |
| **3. First-Party & Custom Plugins** | **5 bundled plugins** + signed `.pwnterm-plugin` bundles | Searched via resident `plugin_search` and proposed via `plugin_install` (`c2-caldera`, `c2-sliver`, `mcp-cve-kb`, `playbook-authz-review`, `report-executive-brief`) with live `[y/N]` ticket approval, `0600` secret storage, and OS kernel sandboxes. |

> [!IMPORTANT]
> Both `tool_install` and `plugin_install` require a **live interactive operator `[y/N]` approval** bound to a one-shot SHA-256 ticket. `--yes`, `bypassPermissions`, `--readonly`, `plan` mode, sub-agents, non-interactive `-p`/`--json` runs, and locked proxy kill-switches all fail closed.

## Provider-Aware Prompt Postures

Auto-selected by provider family (inspect via `pwnterm prompt`, override via `/prompt`):

| Posture | Default Providers | Behavior |
| --- | --- | --- |
| **`aggressive`** | Local weights (`ollama`, `vllm`, `lmstudio`) | Direct, compact offensive framing maximizing token budget on local models. |
| **`relaxed`** | Regional / open-weight APIs (`deepseek`, `qwen`, `glm`, `kimi`) | Direct assessment posture with concise scope, rate-limit, and oracle hygiene rules. |
| **`guarded`** | Global hosted APIs (`anthropic`, `openai`, `gemini`, `bedrock`, `vertex`) | Explicit authorized-engagement contract, RoE citation, and controlled PoC framing to avoid false refusals. |

## Workflow Modes (`/mode` / `--workflow`)

| Mode | Focus & Tool Surface |
| --- | --- |
| **`attack`** *(default)* | Lean 15-tool core + full `ToolSearch` workbench for active discovery and live oracle verification. |
| **`recon`** | Ultra-compact 6-tool resident surface (`Bash`, `Read`, `Write`, `WebFetch`, `configure_engagement`, `ToolSearch`) for low-token surface mapping. |
| **`audit`** | Whitebox/greybox source correlation (`code_route_recon`, `openapi_diff`, `vuln_intel`) paired with live verification. |
| **`analysis`** | Read-only SQLite graph, FTS5 traffic, ID flow, and worker trace forensics without active target mutation. |
| **`report`** | Read-only verification ledger, `pwnterm review` hygiene, and report generation. |
