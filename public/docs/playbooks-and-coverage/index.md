> Canonical HTML: https://pwnterm.sh/docs/playbooks-and-coverage/ | Full index: https://pwnterm.sh/llms.txt

# 15 Bug-Hunt Playbooks, Default OPSEC Tradecraft & Coverage

PwnTerm pairs a **two-layer default OPSEC & engagement tradecraft system (`pwnterm-tradecraft`)** and **15 trigger-loaded MIT vulnerability playbooks** (`≤500`-token idle footprint) with **multi-protocol route discovery/diffing** and an exact **`Endpoint × Role` coverage ledger**.

## Two-Layer Default Engagement Tradecraft (`pwnterm-tradecraft`)

To prevent AI agents from burning engagements on turn 1 while keeping idle prompts ultra-compact, PwnTerm enforces operational hygiene at two complementary layers:

1. **Layer 1 — Task-Bound Red-Lines (`# Engagement`)**: Automatically active across the main session, delegated sub-agents, and parallel DAG hypothesis workers whenever a task is bound (`0` token overhead on non-security chats):
   - **WAF-Aware Progressive Recon**: Probe low-noise `GET/HEAD` for WAF/CDN/rate-limits first; stage port discovery progressively (`known service ports → top 100–1000`; never open with `1-65535` sweeps); throttle and pivot on `429`/`403`/TCP `RST`.
   - **Realistic Personas & Production Safety**: Self-register realistic locale-matched user profiles (banning `pentest*`, `hacker`, `test123`), vault tokens immediately in `upsert_identity` / `identity_session`, mutate only self-created objects, and never lock out real accounts or flood SMS/email/webhook/payment/metered-AI endpoints.
   - **Minimal Proof ("No DB Dumps") & Cleanup Ledger**: Prove impact with `version()`/`current_user`/`COUNT(*)` or `LIMIT 1..3` redacted sample rows unless explicitly ordered (or capturing a single CTF flag); log persistent accounts/files via `memory_note(action="record_cleanup")` into `/cleanup` and redacted `cleanup_manifest.json` exports.
2. **Layer 2 — Built-In `pwnterm-tradecraft` Skill (`SKILL.md` + 3 Progressive References)**: Listed in the resident `# Skill catalog` and auto-loaded on WAF/persona/minimal-proof/port-sweep/cleanup prompts (`references/recon-and-waf.md`, `references/identity-and-safety.md`, `references/minimal-proof-and-cleanup.md`).

## The 15 Built-In Bug-Hunt Playbooks

Compiled into the binary (`bughunt-` and `pwnterm-` prefixes cannot be shadowed by workspace files or plugins) and loaded on demand via `Skill`:

| Playbook | Target Class | Core Methodology & Paired Primitives |
| --- | --- | --- |
| **`bughunt-ad-adcs`** | Active Directory CS (`ESC1..ESC8`) | Offline `ad_triage` Certipy/BloodHound auditing, enrollment principals, EKU/SAN controls, and PKI boundary proof. |
| **`bughunt-ad-kerberos`** | Kerberos Delegation & Roasting | Offline `ad_triage` unconstrained/constrained/RBCD paths, Kerberoast/AS-REP exposure, and ACL escalation edges. |
| **`bughunt-cloud-iam`** | AWS IAM, K8s RBAC & Terraform | Offline `cloud_audit` (`iam:PassRole`, `sts:AssumeRole`, privileged pods, `terraform.tfstate`) + read-only identity checks. |
| **`bughunt-privesc-linux`** | Linux Local Privilege Escalation | `sudo -l`, SUID/capabilities, systemd/cron write paths, container/namespace boundaries, and `bin_triage` ELF checks. |
| **`bughunt-bola`** | BOLA / IDOR | `id_flow_graph` candidate ranking, `traffic_replay_matrix`, and `run_oracle(oracle="bola-diff")`. |
| **`bughunt-auth-boundary`** | BFLA & Auth Bypass | Lower-role admin probing, path/header normalization, `bfla-write` and `auth-boundary` oracles. |
| **`bughunt-backup-exposure`** | Unauth Data & Backups | Archives, debug/metrics routes, schema rejection, and `unauth-exposure` oracle with `nc-<16hex>`. |
| **`bughunt-ssrf`** | Blind & Full SSRF | URL/webhook/PDF sinks, redirect/DNS differentials, `oast_allocate`/`oast_poll`, and `oast-callback` oracle. |
| **`bughunt-sqli`** | SQL / NoSQL Injection | Parameterized baselines + `boolean-diff` and `timing-diff` live verification oracles. |
| **`bughunt-xss`** | Reflected, Stored & DOM XSS | Context/CSP analysis and real DOM execution proof inside the Controlled `browser`. |
| **`bughunt-upload-path`** | Upload, Traversal & LFI | Polyglots, archive slip, `..%2f` normalization, and benign non-destructive readbacks. |
| **`bughunt-jwt`** | JWT, OIDC & Sessions | `alg`/`kid`/`jku` confusion, cross-audience replay, `request_mutator` signing, and `identity_session` checks. |
| **`bughunt-graphql`** | GraphQL Object Graphs | `sync_recon` introspection, nested edge BOLA, mutation mass-assignment, and alias batching. |
| **`bughunt-race`** | TOCTOU Race Conditions | `http_race_probe` HTTP/2 single-packet (`h2_single_packet`) and HTTP/1.1 last-byte synchronized bursts. |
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
