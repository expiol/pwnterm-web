> Canonical HTML: https://pwnterm.sh/docs/orchestration-and-subagents/ | Full index: https://pwnterm.sh/llms.txt

# Hypothesis DAG Scheduler, Sub-Agents & Worker Traces

Complex security engagements rarely proceed down a single linear thread. While probing authentication on `sso.acme.test`, you may simultaneously want a recon worker distilling OpenAPI routes on `api.acme.test` and a browser worker inspecting post-login GraphQL mutations—without burning tokens testing downstream exploitation steps whose prerequisites turned out to be false.

PwnTerm coordinates parallel reasoning through an **Acyclic Hypothesis Prerequisite DAG**, **Non-Blocking L3 Branch Approvals**, **Context-Bound Sub-Agents (`Agent` / `browser_agent`)**, and **Redacted Worker Trace Sharing**.

## Acyclic Hypothesis Prerequisite DAG (`depends_on_json`)

Every hypothesis stored in `platform.db` (`hypotheses` table, proposed via `propose_hypothesis` and updated via `update_hypothesis`) can declare immutable same-task prerequisite IDs (`depends_on`):

```text
[H1: Unauth backup leaks staff emails] ──(verified!)──► [H2: OIDC token exchange accepts staff email]
                                                               │
[H3: Legacy /debug endpoint exposed]   ──(falsified!)─┐        ▼
                                                      ✕  [H4: Replay exchanged token on /v1/admin]
                                                 (auto-cascaded to falsified: zero wasted turns!)
```

### Deterministic Scheduler Rules (`internal/orchestrator`)

1. **Cycle & Cross-Task Rejection**: `propose_hypothesis` validates at creation time that all `depends_on` IDs belong to the same task and form a strict Directed Acyclic Graph (DAG).
2. **Trusted-Evidence Claim Gate**: The autonomous branch scheduler will **only** claim and launch a downstream hypothesis (`H2`) once every upstream prerequisite (`H1`) is backed by **trusted verification authority** (`operator` or `deterministic_rule` oracle receipt). A model merely calling `update_hypothesis(status="confirmed")` without trusted evidence **does not** unlock dependent branches!
3. **Automatic Falsification Cascade**: If `H3` terminates as `falsified`, any dependent branch waiting on `H3` cascades deterministically to `falsified` instead of spinning up doomed LLM worker turns.
4. **Target Gate & Crash Hygiene**: Scheduler workers also honor wildcard `target_approvals` (waiting rather than failing while a host is `pending`) and automatically reset leftover `running` branches back to `pending` after an unclean process restart.
5. **Truth Provenance on Attack Paths**: `attack_paths` computes both `HypothesisTruth` and `AttackPath.EvidenceGrade` (`evidence_backed` vs `possible`) at read time so reports clearly distinguish fully verified multi-step chains from partially hypothesized paths.

## Non-Blocking L3 Branch Approvals & Live Steering

When an autonomous worker reaches a high-impact action ( classified as Level 3 under RoE—for example a state-mutating PoC or sensitive credential check), PwnTerm **freezes only that branch** rather than deadlocking the entire assessment:

```bash title="Inspect & Resolve Frozen L3 Branches"
# List pending branch approval tickets
pwnterm approval list

# Approve or deny one branch while sibling workers keep running
pwnterm approval decide <approval-id> --approve --note "Cleared with staging owner"
```

Need to redirect an active autonomous task or running session without killing it? Push a real-time directive into the task's **Steering Inbox**:

```bash title="Live Steering Without Restarting"
pwnterm steer PWN-1 "Prioritize /api/v2/exports and skip GraphQL introspection on sso.acme.test"
```

The engine drains the Steering Inbox before the next model turn (also available directly from the bottom bar of the `/remote` Kanban board).

## Sub-Agent Isolation & Policy Inheritance (`Agent` / `browser_agent`)

When the primary session delegates focused work via `Agent` or `browser_agent`:

- **Fresh Context Window, Shared SQLite World Graph**: Sub-agents run in isolated message histories (preventing noisy sub-tasks from filling the coordinator's context window) while writing structured assets, traffic, and candidate findings directly into the shared task in `platform.db`.
- **Strict Run-Context Task & Proxy Binding**:
  - If `Agent(task_id="PWN-2")` runs in the background while `PWN-1` is displayed in the TUI, `PWN-2`'s narrow `RoE`, `ScopePolicy`, `~/.pwnterm` host guards, and `ProxyProfile` listener tokens (`<taskID>:<token>@`) bind strictly to `PWN-2`'s Go `context.Context`.
  - Playbook selection for sub-agents uses **tiered intent matching**: matching the sub-agent's own narrow sub-task/hypothesis first, falling back to the parent task goal only when unspecified.
  - Read-only MCP plugin tools authorized for the bound task are automatically exposed to task-bound sub-agents.

## Cross-Worker Trace Sharing (`search_worker_traces`)

When multiple scheduler branch workers and sub-agents explore different parts of a target in parallel, Worker B often needs to know *"Did Worker A already probe `/api/v1/oauth/token` or observe a custom header?"*—without exposing raw unredacted secrets or bloating context.

### How `worker_traces` Works (Schema v17)

1. **Automatic Bounded Capture**: Every tool call executed by scheduler planners, branch workers, and sub-agents records a compact summary row into `worker_traces` via `OnToolCall` hooks:
   - Input capped at `800` runes, output at `1,500` runes, error at `600` runes; ring-capped to the newest `2,000` rows per task (no raw unbounded I/O column exists).
2. **Pre-Persistence Secret Scrubbing**: Before writing to SQLite, PwnTerm scrubs `Authorization` / `Cookie` values, Bearer/JWT/API tokens, passwords, URL userinfo (`user:pass@`), PEM private keys, and base64 image blobs.
3. **Task-Scoped Read-Only Search (`search_worker_traces`)**:
   - Filterable by `worker_kind` (`planner`, `branch_worker`, `subagent`), `tool`, `worker_ref`, `hypothesis_id`, `agent_run_id`, and keyword query.
   - Enforces strict foreign-task rejection (a worker bound to `PWN-2` can never query `PWN-1` traces) and wraps returned snippets in an explicit **`UNTRUSTED` target-data notice** so target payloads inside tool outputs cannot hijack downstream workers.
