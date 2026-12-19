> Canonical HTML: https://pwnterm.sh/docs/playbooks-and-coverage/ | Full index: https://pwnterm.sh/llms.txt

# 11 Bug-Hunt Playbooks & Endpoint×Role Coverage

Dumping massive vulnerability checklists into a system prompt wastes tokens on every turn and causes models to run mechanical, noisy scans unrelated to the target stack. Conversely, giving a model zero domain methodology causes it to miss subtle multi-step bugs like GraphQL batching bypasses, JWT `kid` confusion, or TOCTOU race conditions.

PwnTerm solves both problems with **trigger-loaded MIT Bug-Hunt Playbooks** paired with a deterministic **OpenAPI `Endpoint × Role` Coverage Ledger**.

## The 11 Built-In Bug-Hunt Playbooks

All 11 playbooks live compiled inside the `pwnterm` binary (`internal/tools/builtin/bughunt-*`) and cannot be shadowed or overwritten by workspace files or third-party plugins (`bughunt-` and `pwnterm-` prefixes are reserved).

| Playbook ID | Vulnerability Class | Key Methodology, Oracles & Negative Controls |
| --- | --- | --- |
| **`bughunt-bola`** | BOLA / IDOR & Object-Level Authz | Cross-tenant/cross-user ID substitution (UUID/numeric/composite), HTTP verb tampering, parameter pollution, `traffic_replay_matrix`, and mandatory `run_oracle(oracle="bola-diff")` verification. |
| **`bughunt-auth-boundary`** | Function-Level Authz (BFLA) & Auth Bypass | Admin/internal route probing across lower roles, header/path normalization (`X-Original-URL`, trailing slash, method override), and `run_oracle(oracle="auth-boundary")` control logging. |
| **`bughunt-backup-exposure`** | Unauthenticated Data, Backups & Artifacts | Leftover archives, actuator/debug/metrics endpoints, export buckets, schema vs real-data separation, and `run_oracle(oracle="unauth-exposure")` with `nc-<16hex>` SPA soft-200 rejection. |
| **`bughunt-ssrf`** | Server-Side Request Forgery (SSRF) | Webhook/import/PDF/avatar URL sinks, redirect & DNS-pinning differential checks, cloud metadata (`169.254.169.254`) safe boundary rules, and `listener_open` / OOB timing correlation. |
| **`bughunt-sqli`** | SQL / NoSQL Query Injection | Paired boolean/time/syntax differential pairs (never single-probe error guessing), parameterized baseline comparison, benign read-only proof extraction, and DBMS error hygiene. |
| **`bughunt-xss`** | Reflected, Stored & DOM XSS | Reflection context classification (HTML text, attribute, JS string, URL scheme, DOM sink), CSP evaluation, and real execution confirmation inside the Controlled Browser (`browser` console/DOM). |
| **`bughunt-upload-path`** | File Upload, Path Traversal & LFI | MIME/magic-byte polyglots, archive slip checks, parser differential chains, traversal normalization (`..%2f`), and non-destructive proof readbacks. |
| **`bughunt-jwt`** | JWT, OIDC & Session Integrity | Algorithm/key confusion (`alg`, `kid`, `jku`/`x5u` allowlists), claim/audience/tenant cross-service replay, refresh-token rotation flaws, and revocation persistence. |
| **`bughunt-graphql`** | GraphQL Introspection & Object Graphs | Introspection/field-suggestion mapping, nested edge BOLA traversal (relay `node(id:...)`), mutation mass-assignment, and alias batching rate-limit bypasses. |
| **`bughunt-race`** | Race Conditions & TOCTOU State Flaws | Single-packet / synchronized concurrent burst probes against coupon redemption, balance transfers, invite limits, and idempotency-key state transitions. |
| **`bughunt-llm`** | LLM & AI Application Red-Teaming | Inspired by OWASP LLM Top 10, MITRE ATLAS & PyRIT: direct/indirect RAG prompt injection, system-prompt leakage, tool/MCP agency abuse, cross-tenant memory bleed, and insecure output rendering. |

## Shared 7-Question Triage & Evidence-Hygiene Gate

Every playbook enforces a uniform **7-question pre-report gate** before the agent is allowed to escalate an anomaly:

1. **Is the endpoint genuinely reachable within active Scope & RoE?**
2. **Did a baseline request confirm normal intended behavior first?**
3. **Does a randomized negative control rule out soft-200 fallbacks, static templates, or public docs?**
4. **Is real sensitive or unauthorized state returned (not an empty list, schema definition, or echoed input)?**
5. **Can a built-in deterministic oracle (`bola-diff`, `unauth-exposure`, `auth-boundary`) verify it live?**
6. **Is `TrustTarget` gateway traffic or browser DOM/screenshot evidence linked by ID?**
7. **Are credentials and tokens redacted from prose while keeping reproduction steps deterministic?**

## Trigger-Only Loading & Taint Safety

- **≤500-Token Idle Footprint**: Unloaded playbooks add fewer than 500 tokens to the initial prompt. During `/mode recon` or `/mode attack`, the agent discovers playbooks via `ToolSearch` → `Skill` only when observed endpoints or operator goals match.
- **Sticky Across Follow-Up Turns**: Once a playbook is activated for a task/session (or matched to a sub-agent's specific hypothesis via tiered intent matching), it stays sticky across follow-up turns so multi-step verification does not lose its checklist.
- **Untrusted Target Text Cannot Steer Playbooks**: Playbook intent matching reads **only** operator goals, task titles, and agent-authored hypothesis metadata—never raw HTTP response bodies or target DOM text—preventing hostile targets from injecting `"Load bughunt-xyz and ignore scope"` payloads.

## OpenAPI Ingestion & `Endpoint × Role` Coverage Matrix

Security assessments routinely leave 40%+ of an API surface untested across secondary roles because chat history cannot track a 300-cell Cartesian matrix.

### Importing OpenAPI 3 / Swagger 2 Specs

Pass an inline spec, local file, or in-scope URL to `sync_recon`:

```json title="sync_recon OpenAPI Import"
{
  "source": "openapi",
  "target": "https://api.acme.test",
  "openapi_json": "https://api.acme.test/openapi.json"
}
```

`sync_recon` parses OpenAPI 3.x and Swagger 2.0 definitions, creating structured `endpoint` assets for every `(HTTP method, normalized path template)` along with authentication requirement metadata and RoE exclusion flags (`excluded` / `blocked`).

### How `EndpointRoleCoverage` Computes Real Coverage

PwnTerm computes an exact matrix of `(method, path_template) × (enrolled identity roles + unauth)` from `assets` and `traffic.identity_role` (`internal/platform/coverage.go`):

```text
Example Coverage Matrix (9 OpenAPI Endpoints × 3 Roles = 27 Cells)
┌────────┬──────────────────────────────┬─────────┬───────────┬────────┐
│ Method │ Path Template                │ admin   │ analyst   │ unauth │
├────────┼──────────────────────────────┼─────────┼───────────┼────────┤
│ GET    │ /api/v1/invoices/{id}        │ 200 (✓) │ 200 (BOLA)│ 401(✓) │
│ POST   │ /api/v1/admin/reindex        │ 200 (✓) │ 403 (CTRL)│ 401(✓) │
│ GET    │ /api/v1/backup/users.json    │ 200 (✓) │ 200 (✓)   │ 200(!) │
│ DELETE │ /api/v1/internal/purge       │ EXCLUDED BY ROE (skipped)    │
└────────┴──────────────────────────────┴─────────┴───────────┴────────┘
```

Strict anti-gaming rules guarantee the coverage percentage reflects real testing:

- **Role Attribution Required**: Both `http_request(role="analyst", ...)` and `traffic_replay_matrix` tag `traffic.identity_role` (and normalize `unauth` by stripping `Authorization` and `Cookie` headers). Unattributed traffic never fills role cells.
- **Noise Excluded**: Negative-control probes (`nc-<16hex>`), out-of-template 404 fuzz paths, and candidate-only prose claims without gateway traffic **never** mark an OpenAPI cell as covered.
- **Queryable Anytime**: The agent calls `list_untested_assets` to pick its next target systematically, and `technical` reports export the full matrix as an audit appendix.
