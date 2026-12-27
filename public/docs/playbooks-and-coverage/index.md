> Canonical HTML: https://pwnterm.sh/docs/playbooks-and-coverage/ | Full index: https://pwnterm.sh/llms.txt

# 11 Bug-Hunt Playbooks, Recon Diffs & Coverage

PwnTerm pairs **11 trigger-loaded MIT vulnerability playbooks** (`≤500`-token idle footprint) with **multi-protocol route discovery/diffing** and an exact **`Endpoint × Role` coverage ledger**.

## The 11 Built-In Bug-Hunt Playbooks

Compiled into the binary (`bughunt-` and `pwnterm-` prefixes cannot be shadowed by workspace files or plugins) and loaded on demand via `Skill`:

| Playbook | Target Class | Core Methodology & Paired Primitives |
| --- | --- | --- |
| **`bughunt-bola`** | BOLA / IDOR | `id_flow_graph` candidate ranking, `traffic_replay_matrix`, and `run_oracle(oracle="bola-diff")`. |
| **`bughunt-auth-boundary`** | BFLA & Auth Bypass | Lower-role admin probing, path/header normalization, `bfla-write` and `auth-boundary` oracles. |
| **`bughunt-backup-exposure`** | Unauth Data & Backups | Archives, debug/metrics routes, schema rejection, and `unauth-exposure` oracle with `nc-<16hex>`. |
| **`bughunt-ssrf`** | Blind & Full SSRF | URL/webhook/PDF sinks, redirect/DNS differentials, `oast_allocate`/`oast_poll`, and `oast-callback` oracle. |
| **`bughunt-sqli`** | SQL / NoSQL Injection | Parameterized baselines + `boolean-diff` and `timing-diff` live verification oracles. |
| **`bughunt-xss`** | Reflected, Stored & DOM XSS | Context/CSP analysis and real DOM execution proof inside the Controlled `browser`. |
| **`bughunt-upload-path`** | Upload, Traversal & LFI | Polyglots, archive slip, `..%2f` normalization, and benign non-destructive readbacks. |
| **`bughunt-jwt`** | JWT, OIDC & Sessions | `alg`/`kid`/`jku` confusion, cross-audience replay, `request_mutator` signing, and `identity_session` checks. |
| **`bughunt-graphql`** | GraphQL Object Graphs | `sync_recon` introspection, nested edge BOLA, mutation mass-assignment, and alias batching. |
| **`bughunt-race`** | TOCTOU Race Conditions | `http_race_probe` HTTP/2 single-packet and HTTP/1.1 last-byte synchronized bursts on state transitions. |
| **`bughunt-llm`** | LLM & AI App Red-Teaming | OWASP LLM Top 10 / ATLAS: indirect RAG injection, prompt leakage, MCP tool abuse, cross-tenant memory bleed. |

Every playbook enforces a **7-question pre-report gate**: in-scope reachability, valid baseline, randomized negative control, real sensitive state (not empty/schema/echo), live oracle check where applicable, linked `TrustTarget` ID, and credential redaction. Playbook selection reads **only** operator goals and agent hypotheses—never untrusted target HTTP/DOM text.

## API Spec Ingestion, SAST-to-DAST & Shadow Route Diffing

| Tool | What It Maps into `platform.db` |
| --- | --- |
| **`sync_recon`** | Ingests **OpenAPI 3 / Swagger 2**, **GraphQL introspection**, **gRPC reflection/proto**, and scanner outputs (`subfinder`, `httpx`, `naabu`, `nmap`, `ffuf`, `nuclei`) into normalized `endpoint`/`host` assets. |
| **`js_recon`** | Extracts API routes, GraphQL operations, parameter names, and leaked client secrets from live JS bundles and sourcemaps. |
| **`code_route_recon`** | Whitebox static extractor mapping routes and missing auth guards across Express, Next.js, FastAPI, Flask, Spring, Gin, and Laravel repos. |
| **`openapi_diff`** | Diffs documented specs against live captured `traffic` (including browser CDP HTTPS captures) and JS/code routes to expose undocumented shadow endpoints and auth drift. |
| **`vuln_intel`** | Offline deterministic SemVer advisory matcher correlating fingerprinted service/package versions against `vuln_advisories`. |

## `Endpoint × Role` Coverage Matrix

PwnTerm tracks `(method, path_template) × (enrolled identity roles + unauth)` automatically from `assets` and `traffic.identity_role`:

- **Anti-Gaming Rules**: Requires explicit role attribution (`http_request(role=...)`, `traffic_replay_matrix`, or synced `identity_session`); `unauth` strips `Authorization` and `Cookie` headers. Negative-control probes (`nc-<16hex>`), random 404 fuzz paths, and prose claims never mark cells covered.
- **Systematic Sweep**: Call `list_untested_assets` to target uncovered route×role cells next, and export the full matrix in `technical` reports.
