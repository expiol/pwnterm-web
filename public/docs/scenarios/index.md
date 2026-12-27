> Canonical HTML: https://pwnterm.sh/docs/scenarios/ | Full index: https://pwnterm.sh/llms.txt

# Real-World Security Assessment Scenarios

Five end-to-end patterns showing how PwnTerm's World Graph, progressive SecOps tools, 7 live oracles, zero-MITM Chrome workbench, proxy profiles, zero-key drones, and Proof Capsules compose.

## 1. Multi-Tenant API Authz, ID Dataflow & TOCTOU Race Audit

1. **Seed Specs & Roles**: Import OpenAPI/GraphQL specs (`sync_recon`) and register `org_admin`, `billing_viewer`, and `tenant_b_admin` (`upsert_identity`). Use `openapi_diff` or `code_route_recon` to uncover undocumented shadow endpoints.
2. **Graph Object IDs & Differential Replay**: `id_flow_graph` passively maps JSON resource IDs harvested across roles and ranks BOLA candidates. `traffic_replay_matrix` tests `GET /api/v1/orgs/100/invoices/9001` and `POST /api/v1/orgs/100/refunds` across all roles + `unauth`.
3. **Prove with Live Oracles**:
   - `run_oracle(oracle="bola-diff", ...)` verifies cross-tenant read leaks against a random `nc-<16hex>` negative control.
   - `run_oracle(oracle="bfla-write", ...)` verifies unauthorized state mutation, while `run_oracle(oracle="auth-boundary", ...)` records enforced `403` admin routes as `control_verified`.
   - On coupon or balance endpoints, `http_race_probe` sends barrier-synchronized HTTP/2 single-packet bursts to expose TOCTOU double-spends.
4. **Skeptical Gate & Report**: Run `pwnterm review --task PWN-1` and `/report markdown technical` for the verified findings plus the complete `Endpoint × Role` coverage matrix.

## 2. SSO / Hardware-MFA SPA with Zero-MITM CDP Capture

1. **Launch Scoped Profile**: Run `/remote local` and open `https://app.acme.test` via `browser(action="open", profile="acme-okta")`. Chrome tunnels strictly through the task Egress Gateway (`--proxy-bypass-list=<-loopback>`), blocking out-of-scope trackers automatically.
2. **5-Minute Human Takeover**: Click **Take Control** in the Web UI (locking out agent browser actions), complete WebAuthn/Passkey MFA, pin a visual coordinate note, and click **Release Control**.
3. **Zero-MITM Traffic & Session Sync**: Scoped HTTPS requests/responses and wire headers stream via CDP directly into `platform.db` (`traffic` + FTS5 `traffic_fts`) with **no custom CA certificate required**. `identity_session(action="sync_from_browser")` imports RFC-6265 host/path-isolated cookies (including `HttpOnly`) into API tools (`http_request`, `ws_probe`, `traffic_replay_matrix`) with canary health checks.

## 3. Multi-Proxy Stealth & Selective Burp Inspection

1. **Configure Named Profiles (`~/.pwnterm/config.json`)**: Define `wg-exit` (`socks5h://${WG_USER}:${WG_PASS}@10.8.0.1:1080`, `remoteDns: true`) and `burp-local` (`http://127.0.0.1:8080`). Env secrets resolve in memory only and are stripped from child processes.
2. **Bind Task Allowlist**: Run `/proxy task set --default wg-exit --allow wg-exit,burp-local`.
3. **Fail-Closed Isolation**: General recon and `Bash` tools tunnel through `wg-exit`; targeted PoCs pass `proxy_profile: "burp-local"`. If `wg-exit` drops, its circuit trips fail-closed immediately with zero fallback to direct IP or `burp-local`.

## 4. Zero-Key Multi-Hop Internal Pivoting

1. **Enroll Drones Without API Keys**:
   ```bash
   # Zero-port SSH jumpbox (supervises `pwnterm drone --stdio` over SSH stdin/stdout)
   pwnterm node add dmz-pivot --ssh operator@203.0.113.45:22 --tags internal,dmz

   # Or outbound TLS-fingerprint-pinned drone connecting to self-hosted pwnterm hub
   printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone --connect wss://hub.acme.test:8787 \
     --tls-fingerprint sha256:4b9e...c01a --token-stdin --name recon-vps
   ```
2. **Single- & Two-Hop Execution**: Pass `node="dmz-pivot"` (or `node="lan-worker", via="dmz-pivot"`) on `http_request`, `Bash`, `session_open`, or `browser`. Both Coordinator and Drone independently enforce the signed `RoESyncPayload` and log hops in `relay_audit`.

## 5. Mutator-Aware Proof Capsule & CI Regression Gate

1. **Export Token-Free Capsule**:
   ```bash
   pwnterm proof export --finding fnd_8aaddd0ceaf7 -o capsules/bola-invoices.json
   ```
   Seals role names, redacted URLs, `nc-<16hex>` control URLs, oracle assertions, and any signed `request_mutator` recipe (`mutator_id` digest-verified)—**zero** credentials or response bodies.
2. **Replay in Staging CI**:
   ```bash
   ADMIN_JWT="..." USERB_JWT="..." pwnterm proof replay capsules/bola-invoices.json \
     --identities-file ./roles.json --task PWN-1
   ```
   Exit `0` (`PASS`) fails the PR if still vulnerable; exit `10` (`FIXED`) confirms the patch blocks the attack while preserving valid owner access.
