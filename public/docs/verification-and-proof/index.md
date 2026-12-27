> Canonical HTML: https://pwnterm.sh/docs/verification-and-proof/ | Full index: https://pwnterm.sh/llms.txt

# Server Truth, 7 Live Oracles, Review & Proof Capsules

LLM security agents routinely inflate findings by mistaking SPA `200 OK` HTML fallbacks, public schemas, or reflected error strings for critical bugs. PwnTerm enforces **Server Truth**: model prose never promotes a finding.

## Authority States & Evidence Provenance

| State | How Created | `FindingCount` | Report Section |
| --- | --- | --- | --- |
| **`candidate`** | Default state for every `report_finding` call (`TrustAgent` notes cannot promote it). | `0` | §11 Unverified Candidates Appendix |
| **`control`** | `auth-boundary` oracle proves restricted roles are properly denied (`401`/`403`/`404`). | `0` | Verified Security Controls (never a finding) |
| **`verified`** | `TrustTarget` gateway evidence holds an `operator` check (`pwnterm evidence verify`) or a live Go **`oracle:*:v1`** receipt. | **Counted** | §4 Confirmed Findings, CVSS & Proof Capsules |

## 7 Built-In Deterministic Live Oracles (`run_oracle`)

Every oracle sends **live** scoped requests through the Egress Gateway (never trusting cached responses) and seals a SHA-256 verification receipt:

| Oracle ID | What It Proves Deterministically | Live Controls & Anti-FP Guards |
| --- | --- | --- |
| **`bola-diff`** | Horizontal/cross-tenant object read (`attacker` reads `owner` resource). | Distinct credential fingerprints; `owner` 2xx == `attacker` 2xx (ignoring `volatile_fields`); `unauth` denied; random `nc-<16hex>` path rejected. |
| **`bfla-write`** | Unauthorized privileged/cross-role write or state mutation (`POST`/`PUT`/`PATCH`/`DELETE`). | Restricted role achieves privileged mutation response matching baseline semantics while `unauth` and negative controls reject soft-200 no-ops. |
| **`unauth-exposure`** | Unauthenticated endpoint leaks genuine structured sensitive fields. | All `sensitive_markers` non-empty scalars; rejects OpenAPI/JSON-Schema docs; sibling `nc-<16hex>` path rules out SPA catch-alls. |
| **`auth-boundary`** | Privileged endpoint properly enforces `401`/`403`/`404` against lower roles. | `admin` 2xx + `nc-<16hex>` non-2xx; restricted roles denied on target **while receiving 2xx on `control_url`** (proving token liveness). |
| **`oast-callback`** | Blind SSRF / RCE / XXE triggers a correlated out-of-band DNS/HTTP interaction. | Matches live cryptographic nonce allocated by `oast_allocate` and polled via `oast_poll` against the active probe window. |
| **`boolean-diff`** | Paired boolean injection/logic payloads produce deterministic structural response divergence. | Repeated true/false/baseline agreement pairs + stable content/status separation ruling out nondeterministic page jitter. |
| **`timing-diff`** | Time-based blind injection produces statistically separated latency shifts. | Interleaved zero-delay baseline vs delay probes across multiple rounds to eliminate transient network spikes. |

For vulnerabilities requiring manual confirmation, promote evidence explicitly:
`pwnterm evidence verify --task PWN-1 --evidence ev_01j9... --result confirmed --note "..."`

## Adversarial Finding Skepticism (`pwnterm review`)

Before delivering reports, run deterministic, zero-LLM skepticism checks over workspace findings or a JSON export:

```bash title="Offline Deterministic Finding Review"
pwnterm review --task PWN-1                   # Human-readable skepticism audit
pwnterm review findings.json --json --exit-code # CI gate: exit 10 = refuted, 20 = needs-evidence
```

- **Refutation Rules** (`must not be delivered as verified`): `unobserved_privilege` (claims internal state the agent never observed), `self_described_evidence`, `asserted_verdict`.
- **Needs-Evidence Rules**: `missing_exchange`, `missing_reproduction`, `speculative_impact`, `reflection_only`, `error_not_impact`, `evidence_not_exchange`.
- `pwnterm review` **never upgrades** a finding and abstains when a trusted oracle receipt or operator verification already decided the claim.

## Proof Capsule v1 & Signed Mutator Replay

Export any oracle-verified finding into a credential-free `pwnterm.proof-capsule/1` artifact (`pcap_<24hex>`):

```bash title="Export & Replay Post-Patch"
pwnterm proof export --finding fnd_8aaddd0ceaf7 -o bola.capsule.json
pwnterm proof replay bola.capsule.json --identities-file ./replay-identities.json --task PWN-1
```

- **Zero Secrets + Mutator Integrity**: Stores symbolic role names, redacted URLs, `nc-<16hex>` control URLs, RoE hash snapshots, and—when the probe used `request_mutator`—the **signed `mutator_id` transform recipe** verified by SHA-256 digest before replay. Never stores tokens, cookies, or response bodies.
- **Deterministic CI Exit Codes**: **`0` (`PASS`)** = still vulnerable across agreement runs; **`10` (`FIXED`)** = exploit blocked while baseline/controls stay valid; **`20` (`INCONCLUSIVE`)**; **`30` (`SCOPE`)** = RoE mismatch; **`40` (`INVALID`)** = tampered digest or missing `${ENV}` identity (`--confirm-writes` required for write methods).
- **Report Presets**: `standard` (default redacted technical report + §11 candidates), `executive` (CVSS & business impact, zero raw payloads), and `technical` (adds Evidence Inventory, Verification Ledger, `Endpoint × Role` matrix, and AttackPath grades); audit ZIP bundles offline with `pwnterm verify-bundle <bundle.zip>`.
