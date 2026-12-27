> Canonical HTML: https://pwnterm.sh/docs/architecture/ | Full index: https://pwnterm.sh/llms.txt

# System Architecture & SQLite World Graph (v21)

PwnTerm is a single Go (`1.26+`, `CGO_ENABLED=0`) executable implementing the TUI (`pwnterm`), headless runner (`pwnterm -p`), Web control plane (`pwnterm daemon` / `pwnterm hub`), zero-key edge worker (`pwnterm drone`), and plugin subprocess shim.

## Unified `~/.pwnterm` Isolation

All runtime state lives under one owner-only directory (`~/.pwnterm`, override via `PWNTERM_HOME`).

> [!IMPORTANT]
> The entire `~/.pwnterm` tree is unconditionally blocked at the permission gate across `Read`, `Glob`, `Grep`, `Write`, `Edit`, `MultiEdit`, `Bash`, `session_open`, and `session_send` (symlink-aware and non-taint-dependent). Hostile target responses cannot coerce the agent into reading `config.json`, `platform.db`, `plugin-lock.json`, or keys.

## SQLite World Graph (`platform.db`, Schema v21)

`platform.db` runs in `WAL` mode (`0600`), serving concurrent TUI turns, background sub-agents, and `/remote` workspaces without external servers.

| Domain | Core Tables (through Migration v21) | Responsibility |
| --- | --- | --- |
| **Policy & Scope** | `tasks`, `roe_versions`, `target_approvals`, `task_criteria` | Task scope, versioned SHA-256 RoE contracts, wildcard Target Gate states (`pending`/`approved`/`denied`), proxy/plugin allowlists, and completion criteria. |
| **Surface & ID Flow** | `assets`, `identities`, `resource_objects`, `vuln_advisories`, `graph_edges`, `facts` | Hosts, ports, services, OpenAPI/GraphQL/gRPC routes; role credentials + `identity_session` metadata; passive JSON object ID graphs (`id_flow_graph`); SemVer advisory cache (`vuln_intel`); and provenance-checked facts. |
| **Traffic & CAS Blobs** | `traffic`, `traffic_fts`, `artifacts` | Redaction-aware HTTP/HTTPS/WS exchanges (including zero-MITM Chrome CDP captures), **FTS5 `trigram` full-text index** (`traffic_fts`), and content-addressed SHA-256 CAS binary spill for large bodies. |
| **SecOps Primitives** | `oast_endpoints`, `oast_interactions`, `request_mutators`, `race_probe_runs` | Correlated blind OAST callbacks (`oast_allocate`/`oast_poll`), reusable signed declarative/sandboxed request mutators, and HTTP/2 single-packet / last-byte race run transcripts. |
| **Scheduling & Traces** | `hypotheses`, `agent_runs`, `run_events`, `worker_traces` | Acyclic `depends_on_json` hypothesis DAGs, crash-safe run checkpoints with CNY/USD cost totals, and secret-scrubbed cross-worker tool summaries (ring-capped at 2,000 rows/task). |
| **Truth & Fleet Audit** | `findings`, `evidence`, `evidence_links`, `evidence_verifications`, `retests`, `nodes`, `relay_audit`, `c2_actions` | `candidate` vs `verified` split, `TrustAgent` vs `TrustTarget` provenance, 7-oracle / operator verification receipts, capsule retest history, dual-end drone relay audit, and idempotent C2 action state. |

## Scanner Distillers & CAS Archiving

Raw CLI output floods context windows. PwnTerm intercepts high-volume tools (`sync_recon` and built-in distillers for `subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, `nuclei`, plus large HTTP bodies):

1. **CAS Cold Spill**: Raw output and binary payloads write once to content-addressed SHA-256 storage on disk.
2. **Structured Upsert**: Parsers normalize hosts, ports, tech stacks, advisories, and OpenAPI/GraphQL/gRPC route templates into deduplicated SQLite rows.
3. **Delta Summary**: The model receives concise new-asset deltas, Target Gate notifications, and `read_artifact_slice` byte/line pointers.

## Lossless Compaction Rehydration

When prompt usage hits `ContextWindow - ContextReserveTokens` (or you run `/compact`):

1. Recent turns (`KeepRecentTokens`) stay verbatim so active tool chains remain intact, while older prose compacts.
2. PwnTerm queries `platform.db` live to inject an authoritative **Engagement Rehydration Block**: active task/RoE hash, proxy lock, identity role names, live PTY/Browser/OAST/Mutator handles, verified findings vs candidates vs controls, falsified dead ends, and top untested `Endpoint × Role` cells.
