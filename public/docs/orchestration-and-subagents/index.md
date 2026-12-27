> Canonical HTML: https://pwnterm.sh/docs/orchestration-and-subagents/ | Full index: https://pwnterm.sh/llms.txt

# Hypothesis DAG Scheduler, Sub-Agents & Worker Traces

PwnTerm coordinates parallel exploration without burning tokens on dead-end chains via an **Acyclic Hypothesis DAG**, **Non-Blocking L3 Branch Approvals**, **Isolated Sub-Agents**, and **Secret-Scrubbed Worker Traces**.

## Acyclic Hypothesis DAG & Fact Provenance (`internal/orchestrator`)

Hypotheses in `platform.db` (`propose_hypothesis` / `update_hypothesis`) declare immutable same-task prerequisite IDs (`depends_on`):

1. **Strict DAG Validation**: Rejects cycles and cross-task edges at creation time.
2. **Trusted-Evidence & `VerifyFactProvenance` Gate**: Downstream branches launch **only** when upstream prerequisites hold trusted verification authority (`operator` or live `oracle:*:v1` receipts) and provenance-verified facts (`VerifyFactProvenance`). Unbacked model `status="confirmed"` claims never unlock dependent branches.
3. **Falsification Cascade & Target Gate Wait**: If an upstream hypothesis is `falsified`, dependent branches cascade automatically to `falsified` with zero wasted LLM turns. Branches targeting `pending` wildcard hosts wait cleanly until Target Gate resolution, and interrupted `running` branches reset to `pending` on restart.
4. **Read-Time Chain Grading**: `attack_paths` computes live `EvidenceGrade` (`evidence_backed` vs `possible`) so reports separate proven multi-step chains from partial hypotheses.

## Non-Blocking L3 Approvals & Live Steering

High-impact Level-3 actions freeze **only that branch** while sibling workers keep progressing:

```bash title="Resolve Branch Tickets & Steer Live Tasks"
pwnterm approval list
pwnterm approval decide <approval-id> --approve --note "Cleared with staging owner"

# Inject a real-time directive drained before the next model turn
pwnterm steer PWN-1 "Prioritize /api/v2/exports and skip GraphQL introspection on sso.acme.test"
```

## Sub-Agent Isolation (`Agent` / `browser_agent`) & `worker_traces`

- **Isolated Context, Shared World Graph**: Sub-agents run in clean message windows (keeping noisy sub-tasks out of coordinator context) while writing assets, traffic, and candidate findings to the shared task in `platform.db`.
- **Context-Pinned Task Policy**: Run context strictly binds the target task's RoE, `~/.pwnterm` guards, `--readonly` / `--disallow-tools` limits, `<taskID>:<token>@` `ProxyProfile` tokens, tiered playbook matching, and authorized read-only MCP plugins.
- **Scrubbed Cross-Worker Trace Search (`search_worker_traces`)**:
  - Planner, branch-worker, and sub-agent tool calls record bounded summaries (`800` input / `1,500` output / `600` error runes; newest `2,000` rows/task) into `worker_traces`.
  - Pre-persistence scrubbing strips `Authorization`/`Cookie` headers, Bearer/JWT/API keys, passwords, URL userinfo, PEM keys, and base64 blobs.
  - Strictly task-scoped (`PWN-2` workers cannot read `PWN-1` traces) and wrapped in `UNTRUSTED` taint notices.
