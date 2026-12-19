> Canonical HTML: https://pwnterm.sh/docs/verification-and-proof/ | Full index: https://pwnterm.sh/llms.txt

# Server Truth, Deterministic Oracles & Proof Capsules

The single biggest failure mode of LLM security agents is **hallucinated or unverified vulnerability inflation**: an agent sees an HTTP `200 OK` returning a single-page-app `index.html` fallback, an OpenAPI schema document, or a harmless public metadata blob, and writes a dramatic "Critical Unauthenticated Data Exposure" finding.

PwnTerm eliminates prose-driven finding inflation by enforcing **Server Truth** in `internal/platform` and `internal/verify`.

## Candidate vs. Control vs. Verified Authority

Every observation in PwnTerm belongs to one of three mutually exclusive authority states:

| State | How It Is Created | Counts in `FindingCount`? | Where It Appears in Reports |
| --- | --- | --- | --- |
| **`candidate`** | Default state whenever the model calls `report_finding` (or when `verifier_agent` / custom probes run). | **No (`0`)** | Listed transparently in **§11 Unverified Candidates Appendix** with limitations noted. |
| **`control`** (`control_verified`) | Live `auth-boundary` oracle confirms restricted roles are properly denied (`401`/`403`/`404`) while admin succeeds. | **No (`0`)** | Recorded as verified defensive architecture; **never** attaches to or promotes a finding. |
| **`verified`** | Linked `TrustTarget` evidence holds a valid verification receipt from **`operator`** (`pwnterm evidence verify`) or a whitelisted **`deterministic_rule`** built-in oracle (`oracle:bola-diff:v1`, `oracle:unauth-exposure:v1`). | **Yes** | Primary **§4 Confirmed Findings** section, CVSS breakdown, Board count, and Proof Capsule export. |

### Evidence Provenance Tiers (`TrustAgent` vs. `TrustTarget`)

- **`TrustAgent`**: Free-text summaries, model reasoning, `record_evidence` calls without a gateway traffic/artifact reference, and C2 command output artifacts. `TrustAgent` items are preserved for operator context but **cannot** promote a finding.
- **`TrustTarget`**: Immutable HTTP request/response records captured directly by the Egress Scope Gateway (`traffic`), browser screenshots/downloads, and oracle probe transcripts.
- **Read-Time Authority Recomputation**: `AttackPath.FullyVerified` and finding verification states are recomputed from live trusted evidence links (`supports` / `reproduces` minus `contradicts`). Deleting or contradicting evidence automatically downgrades stale claims.

## Built-In Deterministic HTTP Oracles (`run_oracle`)

PwnTerm ships three non-LLM, pure-Go verification oracles (`version = 1`). Every oracle dials **live** requests through the task's Egress Scope Gateway (never reading cached traffic; fail-closed if no scoped egress hook is bound) and writes a cryptographic receipt digest.

### 1. `bola-diff` — Object-Level Authorization Differential

Proves that a horizontal or lower-privileged `attacker` role can read an object belonging to `owner` on an authenticated endpoint:

1. **Pre-Flight Guards**: Validates URL↔finding binding, ensures `owner` and `attacker` credentials have distinct fingerprints (rejects self-comparison), and blocks inverted privileged-attacker configurations.
2. **Live Probe Sequence**:
   - `baseline` (`owner` role) → expects `2xx` containing the target resource (optionally asserting `owner_field == owner_value` and non-matching `attacker_subject`).
   - `positive` (`attacker` role) → expects `2xx` whose canonical JSON body (ignoring metadata-only `volatile_fields` such as `request_id` or `timestamp`) matches the owner's object.
   - `control` (`unauth` role, all auth/cookie headers stripped) → must be **denied** (non-2xx), proving the endpoint is not simply public.
   - `negative_control` (`attacker` role, last path segment replaced with random `nc-<16hex>`, e.g., `/api/v1/invoices/nc-7e3a91c04f2b8810`) → must **not** reproduce the object or return an identical 2xx shell.
3. **Verdict**: `vulnerable` (mints `oracle:bola-diff:v1` trusted verification) or `insufficient` (leaves candidate unverified without poisoning the ledger).

### 2. `unauth-exposure` — Sensitive Unauthenticated Data Exposure

Proves that an unauthenticated endpoint leaks genuine sensitive structured data rather than a soft-200 SPA shell or API documentation schema:

1. **Live Probe Sequence**:
   - `positive` (`unauth` role) → expects `2xx` containing **all** declared `sensitive_markers` with non-empty scalar values, and explicitly rejects OpenAPI/Swagger/JSON-Schema documents (`openapi`, `$schema`, `paths`, `definitions`).
   - `baseline` (optional authenticated `baseline_role`) → confirms consistency when provided.
   - `negative_control` (`unauth` role against sibling nonexistent path `.../nc-<16hex>`) → must return non-2xx or fail marker/hash comparison, eliminating SPA catch-all routers (`200 OK` HTML/JSON shells).
2. **Verdict**: `vulnerable` (`oracle:unauth-exposure:v1`) or `insufficient`.

### 3. `auth-boundary` — Enforced Administrative Boundary Control

Proves that a privileged endpoint properly blocks unauthorized roles without endpoint-wide outage:

1. **Live Probe Sequence**:
   - `baseline` (`admin` role) → expects `2xx` on the privileged URL, while `admin` negative control (`nc-<16hex>`) returns non-2xx.
   - `positive` (`restricted` roles, e.g., `["analyst", "unauth"]`) → expects every restricted role to be denied (`401`, `403`, or `404`).
   - `control` (`control_url`, e.g., `/api/v1/me`) → confirms at least one non-`unauth` restricted role receives `2xx` on a normal endpoint, proving its token is alive and the denial is genuinely endpoint-specific!
2. **Verdict**: `boundary_enforced` (writes `control_verified` control evidence; **never** verifies a finding) or `bypass_observed` (alerts the agent to investigate a potential privilege escalation candidate).

### Manual Operator Verification

For vulnerability classes outside HTTP read differentials (for example blind OOB SSRF, complex race conditions, or manual browser PoCs), operators hold an explicit CLI promotion command:

```bash title="Operator-Only Promotion"
pwnterm evidence verify \
  --task PWN-1 \
  --evidence ev_01j9abc... \
  --result confirmed \
  --note "Verified out-of-band DNS/HTTP callback payload on staging listener"
```

## Proof Capsule v1 (`pwnterm proof export | replay`)

A **Proof Capsule** (`schema: "pwnterm.proof-capsule/1"`) is a portable, deterministic regression artifact exported from any finding verified by `bola-diff` or `unauth-exposure`.

### Zero-Secret Design & Canonical Digest

- **Role Names Only**: A capsule stores symbolic role names (`admin`, `analyst`, `unauth`), HTTP methods, redaction-verified URLs (`platform.RedactURL(url) == url`), `redactedQueryKeys` (where sensitive query values become literal `"REDACTED"`), the exact `nc-<16hex>` negative-control URL, oracle assertions, and per-probe baseline status/SHA-256 hashes. **It never stores `Authorization` headers, cookies, tokens, or response bodies.**
- **Deterministic Integrity**:
  - `contentHash = sha256(canonical_json_without_id_and_digest)`
  - `capsuleId = "pcap_" + contentHash[:24]`
  - `capsuleDigest = sha256(canonical_json_without_digest)`
- **Pinned Scope & RoE Snapshot**: Records exact `include`, `exclude`, `allowedPorts`, `allowPrivateIps`, and `roe.{version, hash}` at export time.

### Exporting & Replaying After a Patch

```bash title="Exporting & Replaying a Proof Capsule"
# 1. Export capsule for a verified finding
pwnterm proof export --finding fnd_8aaddd0ceaf7 -o bola-invoices.capsule.json

# 2. Supply fresh replay credentials via an identities file (${ENV} supported)
cat > replay-identities.json <<'EOF'
{
  "org_admin":      {"headers": {"Authorization": "Bearer ${STAGE_ADMIN_JWT}"}},
  "tenant_b_admin": {"headers": {"Authorization": "Bearer ${STAGE_TENANTB_JWT}"}},
  "query":          {"api_key": "${STAGE_QUERY_KEY}"}
}
EOF

# 3. Replay through the scope/RoE-enforcing egress gateway (defaults to 2 agreement runs)
pwnterm proof replay bola-invoices.capsule.json \
  --identities-file replay-identities.json \
  --task PWN-1
```

### `pwnterm proof replay` Exit Codes

| Exit Code | Status | Meaning |
| --- | --- | --- |
| **`0`** | `PASS` | Vulnerability **still reproduces** identically across all runs (`--runs 2` by default). |
| **`10`** | `FIXED` | Vulnerable assertions no longer hold (e.g., attacker now receives `403`) **and** baseline/negative-control sanity checks pass. |
| **`20`** | `INCONCLUSIVE` | Runs disagreed, negative control failed, or upstream server returned transient 5xx/transport error. |
| **`30`** | `SCOPE` | Capsule scope/RoE snapshot disagrees with active task RoE, or kill-switch/egress policy denied a probe **before** sending. |
| **`40`** | `INVALID` | Tampered `capsuleDigest`, unsupported oracle, or unresolved `${ENV}` / `redactedQueryKeys` credential. |
| **`1`** | `ERROR` | Unexpected internal/CLI runtime error. |

> [!NOTE]
> `GET`, `HEAD`, and `OPTIONS` capsules replay automatically. Any manually crafted write-method probe requires `--confirm-writes` and forces `--runs 1`. Replay writes nothing to `platform.db` unless `--record` is passed (which appends a `retests` record without altering verification history).

## Report Presets & Offline Bundle Verification

| Report Preset (`--template`) | Target Audience | Contents Included |
| --- | --- | --- |
| **`standard`** *(default)* | Engineering & AppSec leads | Scope, executive summary, verified findings (§4) with redacted HTTP proof & repro steps, remediation, and unverified candidates appendix (§11). |
| **`executive`** | CISO, management, compliance | Scope, verified finding titles/severities/CVSS, business impact, remediation roadmap, and candidate count/limitations—**zero raw HTTP bodies, curl commands, or identity headers**. |
| **`technical`** | Senior security reviewers | Everything in `standard` plus full Evidence Inventory, Verification Ledger (`oracle:*:v1` digests), Host & `Endpoint × Role` Coverage matrices, and `AttackPath` truth grades. |

Exported ZIP bundles (`pwnterm report bundle` / `/report zip`) mask all secret values inside `identities.json` while keeping raw captured target evidence intact, and can be audited offline on any air-gapped machine with `pwnterm verify-bundle <bundle.zip> [--json]`.
