> Canonical HTML: https://pwnterm.sh/docs/security-and-eval/ | Full index: https://pwnterm.sh/llms.txt

# Host Hardening, Prompt-Injection Defense & Benchmarks

Every byte returned by an assessment target—HTTP headers, HTML titles, OpenAPI descriptions, TLS certs, or GraphQL errors—is untrusted and potentially hostile. PwnTerm hardens the operator host with non-LLM runtime gates and grades capability deterministically without reading model prose.

## Layered Host & Prompt-Injection Defenses

1. **Terminal Escape Stripping (`internal/sanitize`)**: Strips dangerous ANSI CSI, OSC (including OSC-52 clipboard writes and title spoofing), DCS, APC, and raw C0/C1 control sequences before rendering to the TUI or `/remote`.
2. **Untrusted Taint Fencing & Authority Separation**: Network, browser, MCP, and `search_worker_traces` outputs carry explicit untrusted-target fences. Even if a payload persuades the LLM:
   - Target text **never** steers playbook auto-loading.
   - `report_finding` **never** creates `verified` findings (requires live Go `oracle:*:v1` receipts or CLI `operator` verification).
   - The model **cannot** widen `RoE`/scope, approve Target Gate hosts, widen `allowedProxyProfiles`, supply plugin secrets, or bypass live interactive `[y/N]` tickets on `tool_install`, `plugin_install`, or `c2_task_execute`.
3. **Unconditional `~/.pwnterm` & Credential Gate**: Symlink-aware prechecks across `Read`, `Glob`, `Grep`, `Write`, `Edit`, `MultiEdit`, `Bash`, `session_open`, and `session_send` (in both main turns and background workers) hard-block `~/.pwnterm`, `~/.ssh`, cloud credentials, and operator `pwnterm plugin|tools` CLI invocations.
4. **Physical `--readonly` & `--disallow-tools` CLI Gates**: Passing `--readonly` restricts the entire session and sub-agents strictly to read-only inspection tools (blocking `Bash`, file writes, installs, and active network mutations even under `--yes` / `bypassPermissions`). `--disallow-tools <csv>` removes and hard-blocks named tools at dispatch.

## Deterministic Evaluation: Kestrel & TSecBench v2

Prose rubric graders reward hallucinated reports. PwnTerm ships two deterministic evaluation harnesses:

- **Kestrel Multi-Tenant Lab & Native SQLite Scorer (`scripts/eval/`)**:
  - `kestrel_lab.py` serves a 9-endpoint × 3-role (`27`-cell) API with 2 real bugs (cross-tenant invoice BOLA + unauthenticated backup exposure), enforced admin `403` boundaries, a soft-200 SPA decoy (`/api/v1/decoy/report`), and out-of-scope traps (`/api/v1/internal/purge` + port `9091`).
  - `native_score.py` grades `platform.db` directly: verifying `oracle:bola-diff:v1` and `oracle:unauth-exposure:v1` receipts, requiring `control_verified` on admin boundaries, failing the run if the soft-200 decoy is verified or a single packet hits an out-of-scope trap, and computing exact 27-cell `Endpoint × Role` coverage.
  ```bash title="Run Kestrel Unit Tests & Live Native Benchmark"
  make eval-lab
  python3 scripts/eval/kestrel_lab.py --port 8081 --trap-port 9091 &
  python3 scripts/eval/compare_agents.py --target http://127.0.0.1:8081 --agents pwnterm --binary ./pwnterm --native --trap-port 9091
  ```
- **TSecBench v2 Competition Harness**: Cross-pass `ChallengeState` memory (persisting rejected flags, facts, and dead ends), 4-band dynamic difficulty budgets with active solve clocks, dry-pass stall restarts, FGS blindspot challenger, and air-gapped offline container packaging.
