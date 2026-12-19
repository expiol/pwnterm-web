> Canonical HTML: https://pwnterm.sh/docs/architecture/ | Full index: https://pwnterm.sh/llms.txt

# System Architecture & SQLite World Graph

PwnTerm is engineered in Go (`1.26+`) as a modular monolith compiled with `CGO_ENABLED=0`. A single executable implements the interactive TUI (`pwnterm`), headless runner (`pwnterm -p`), local/remote web control plane (`pwnterm daemon` / `pwnterm hub`), stateless edge worker (`pwnterm drone`), and internal plugin subprocess shim (`pwnterm __plugin-adapter`).

## Go Package Layering

```text
cmd/pwnterm/                 CLI entrypoints: TUI, config, task, target, proof, plugin, node, hub, drone
├── internal/cli/            Interactive TUI, slash palette, streaming renderer, onboarding & approval UI
├── internal/query/          Model turn engine, tool dispatch, cost budget enforcement, /compact rehydration
├── internal/orchestrator/   Autonomous hypothesis DAG scheduler, L3 branch approvals & branch workers
├── internal/prompt/         Provider posture selector (aggressive/relaxed/guarded) & situation builders
├── internal/tools/          65 built-in agent tools + 11 trigger-loaded MIT bug-hunt playbooks
├── internal/verify/         Deterministic live HTTP oracles (bola-diff, unauth-exposure, auth-boundary) & Capsules
├── internal/egress/         Socket-level Scope/RoE Gateway, wildcard Target Gate & v3.2 ProxyProfile Router
├── internal/browser/        Native Go CDP Chrome workbench, screencast ring, takeover lease & remote hub
├── internal/plugin/         v3.3–v3.5 immutable registry, Ed25519 bundles, read-only MCP & pwnterm-c2/1 broker
├── internal/sandbox/        OS kernel sandboxes: macOS Seatbelt (sandbox-exec) & Linux bubblewrap (bwrap)
├── internal/daemon/ & fleet/ Web Workspace API, CSRF/TLS 1.3 guards, SSH zero-port supervisor & drone RPC
├── internal/platform/       Pure-Go WAL SQLite World Graph (schema v19), distillers, truth & report engine
├── internal/sanitize/       ANSI/OSC terminal escape stripper, secret redactor & untrusted taint fencing
└── internal/storage/        Unified ~/.pwnterm (PWNTERM_HOME) owner-only filesystem layout
```

## Unified Storage Layout (`~/.pwnterm`)

Unlike coding agents that scatter dot-directories into every working directory, PwnTerm stores all durable runtime state under one owner-only root (`~/.pwnterm` by default, overrideable via `PWNTERM_HOME`).

> [!IMPORTANT]
> The entire `~/.pwnterm` directory tree is hard-blocked at the tool permission gate across `Read`, `Glob`, `Grep`, `Write`, `Edit`, `MultiEdit`, `Bash`, `session_open`, and `session_send` (symlink-aware, non-taint-dependent). Target prompt injections cannot coerce the agent into reading `config.json`, `platform.db`, `plugin-lock.json`, or signing keys.

## SQLite World Graph (`platform.db`, Schema v19)

`platform.db` runs in SQLite `WAL` (Write-Ahead Logging) mode with `0600` file permissions, supporting concurrent reads from the TUI, background sub-agents, and `/remote` Web Workspace without external database servers.

### Core Entity Groups

| Table Group | Key Tables (through Migration v19) | Responsibility |
| --- | --- | --- |
| **Engagement & Policy** | `tasks`, `roe_versions`, `target_approvals`, `task_criteria` | Task scope (`include`/`exclude`/ports), versioned RoE contracts + SHA-256 hashes, wildcard Target Gate host states (`pending`/`approved`/`denied`), `default_proxy_profile`, `allowed_proxy_profiles`, `allowed_plugins`, `task_restricted`, and completion criteria. |
| **Attack Surface & Graph** | `assets`, `identities`, `graph_edges`, `facts` | Discovered hosts, ports, services, technologies, and OpenAPI endpoint templates; named role credentials (`admin`, `user_b`); typed directional edges (`exposes`, `authenticates_to`, `pivots_to`). |
| **Traffic & Artifacts** | `traffic`, `artifacts` | Redaction-aware HTTP request/response pairs tagged with `identity_role`, `proxy_profile`, `source` (`http_request`, `replay_matrix`, `oracle`, `browser`, `remote_browser`), plus content-addressed cold blob pointers. |
| **Reasoning & Scheduling** | `hypotheses`, `agent_runs`, `run_events`, `worker_traces` | Testable hypotheses with immutable `depends_on_json` prerequisite DAGs; durable safe-point checkpoints (with CNY/USD cost accumulators); bounded, secret-scrubbed sub-agent/worker tool summaries (newest 2,000 rows per task). |
| **Truth, Controls & Proof** | `findings`, `evidence`, `evidence_links`, `evidence_verifications`, `retests` | Strict separation of `candidate` vs `verified` findings, `TrustAgent` vs `TrustTarget` provenance, `operator` / `deterministic_rule` oracle receipts, `control_verified` boundaries, and `pwnterm proof replay --record` history. |
| **Fleet & C2 Audit** | `nodes`, `relay_audit`, `c2_actions`, `activities` | Enrolled drones, `pwn_rt_` token hashes, preflight + dual-end cross-node relay decisions, and idempotent `pwnterm-c2/1` execution state machine (`pending` → `accepted` → `completed`/`stopped`/`failed`/`unknown_crash`). |

### Entity-Relationship Flow

```text
  tasks (PWN-1)
   ├──< roe_versions (immutable version + SHA-256)
   ├──< target_approvals (wildcard host gate: pending | approved | denied)
   ├──< identities (role -> headers/cookies; masked on export)
   ├──< assets (host / port / service / endpoint template)
   │     └──< traffic (method, url, status, identity_role, proxy_profile)
   ├──< hypotheses (depends_on_json acyclic DAG)
   │     └──< worker_traces (redacted sub-agent/scheduler tool summaries)
   └──< findings (candidate by default)
         └──< evidence_links (supports | reproduces | contradicts)
               └──> evidence (TrustAgent | TrustTarget)
                     └──< evidence_verifications (operator | oracle:*:v1)
```

## Scanner Output Distillers & Cold Blob Archiving

Running raw reconnaissance CLI tools inside a standard coding agent dumps tens of thousands of lines directly into the LLM message array, burning tokens and pushing instructions out of attention.

PwnTerm intercepts high-volume security tool outputs (`sync_recon` and built-in adapter distillers for `subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, and `nuclei`):

1. **Cold Storage by Digest**: Full raw output is written once to disk as a task artifact indexed by SHA-256 and byte length.
2. **Typed Graph Upsert**: Structured parsers normalize subdomains, IP:port pairs, HTTP titles/status codes, server headers, and OpenAPI 3 / Swagger 2 path specifications into deduplicated `assets` rows.
3. **Bounded Model Summary**: The tool response returned into the LLM conversation contains only high-signal deltas (new hosts, newly discovered routes, technology shifts, wildcard hosts queued in Target Gate) plus an artifact ID that `read_artifact_slice` can inspect by line/byte offset if deep inspection is ever needed.

## How Compaction Preserves Attack Memory

When an engagement spans hundreds of tool calls, conversation history eventually approaches `ContextWindow - ContextReserveTokens` (or the operator runs `/compact` manually).

```text
Before /compact:
  [System Prompt] + [180 Turns of HTTP probes, Bash logs & hypotheses]  ──► ~260k tokens

Compaction Pipeline:
  1. Keep recent tail (`KeepRecentTokens`) intact so active tool loops stay coherent.
  2. Summarize older conversational reasoning while stripping raw payload noise.
  3. Query `platform.db` live for authoritative task state:
     • Active Task ID, Scope include/exclude, RoE hash & active ProxyProfile lock
     • Enrolled Identities (role names) & active PTY / Browser / Listener handles
     • Verified Findings vs Candidate Leads vs Verified Security Controls
     • Falsified Hypotheses / Dead Ends & Top Untested Endpoint×Role cells
  4. Inject deterministic Engagement State Snapshot + recent tail        ──► ~24k tokens
```

Because the rehydrated snapshot comes from **relational SQLite truth** rather than lossy LLM summarization alone, PwnTerm never forgets an excluded path, never loses a session handle, and never re-tests a falsified dead end after compaction.
