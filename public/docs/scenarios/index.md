> Canonical HTML: https://pwnterm.sh/docs/scenarios/ | Full index: https://pwnterm.sh/llms.txt

# Real-World Security Assessment Scenarios

This chapter walks through five end-to-end engagement patterns showing how PwnTerm's World Graph, proxy profiles, verification oracles, controlled browser, zero-key drones, and Proof Capsules compose in practice.

## Scenario 1: Multi-Tenant SaaS API Authorization Audit (BOLA & BFLA)

**Goal:** Audit a 60-endpoint REST API (`api.acme.test`) across three roles (`org_admin`, `billing_viewer`, and `tenant_b_admin`) without missing untested route×role combinations or reporting soft-200 false positives.

### Operator Workflow

1. **Seed Scope, OpenAPI & Identities**:
   Start `pwnterm` and provide the OpenAPI URL plus test tokens for the three roles. PwnTerm creates `PWN-1`, stores the three identities in `platform.db`, and imports all 60 route templates via `sync_recon(openapi_json=...)`.
2. **Track Untested Cells**:
   Switch to `/mode recon` for cheap initial surface mapping, then `/mode attack`. The agent calls `list_untested_assets` and sees `60 routes × 4 roles (including unauth) = 240` cells in the `EndpointRoleCoverage` matrix.
3. **Differential Replay & Live Oracle Proof**:
   - On `GET /api/v1/orgs/100/invoices/9001`, `traffic_replay_matrix` shows `org_admin -> 200`, `tenant_b_admin -> 200`, `unauth -> 401`.
   - The agent files a `candidate` finding and immediately runs `run_oracle` with `oracle="bola-diff"`, `owner="org_admin"`, `attacker="tenant_b_admin"`, `owner_field="org_id"`, `owner_value="100"`.
   - The oracle verifies the live cross-tenant leak AND probes `/api/v1/orgs/100/invoices/nc-a81f04c92d11e07b` to confirm nonexistent IDs return `404` rather than a generic `200`, promoting the finding to **`verified`**.
   - On `POST /api/v1/admin/users`, `run_oracle(oracle="auth-boundary", admin="org_admin", restricted=["billing_viewer", "unauth"], control_url="https://api.acme.test/api/v1/profile")` confirms `403 Forbidden` is properly enforced and records a **`control_verified`** entry instead of a false positive.
4. **Deliver**:
   Run `/report markdown technical` to output the verified BOLA proof alongside the complete `60 × 4` route-by-role coverage appendix.

---

## Scenario 2: Modern SPA with Enterprise SSO / Hardware MFA

**Goal:** Test an authenticated React single-page application (`app.acme.test`) gated behind Okta WebAuthn/Passkey MFA that headless scripts cannot log into autonomously.

### Operator Workflow

1. **Open `/remote` & Launch Named Persistent Browser Profile**:
   Run `/remote local` in the TUI to open the local Web Workspace. Ask the agent (or let it call `browser`) to open `https://app.acme.test` using a persistent named profile:
   ```json
   {"action": "open", "url": "https://app.acme.test", "profile": "acme-okta-admin"}
   ```
   Because `browser` routes Chrome through the PwnTerm Egress Scope Gateway (`--proxy-bypass-list=<-loopback>`), even third-party tracker subresources or out-of-scope redirects are blocked automatically.
2. **Human Takeover for MFA**:
   In the Web Workspace **Browser** tab, click **Take Control**. This acquires a 5-minute operator lease (blocking agent `browser` actions with HTTP `409` / tool refusal while you interact). Complete the Okta SSO + MFA flow directly in the live viewport, drop an annotation pin on the billing settings widget (`"Check GraphQL mutation when toggling seat count"`), and click **Release Control**.
3. **Sync Session Cookies & Delegate to `browser_agent`**:
   - The agent reads your annotation via `browser(action="annotations")`, exports `HttpOnly` session cookies via `browser(action="cookies")` into `upsert_identity(role="sso_admin")`, and delegates DOM/XHR testing to `browser_agent`.
   - All plain-HTTP gateway traffic, HAR exports, console errors, and full-page PNG screenshots attach automatically to `PWN-2` as `TrustTarget` evidence, and the local 300-frame JPEG screencast player lets you scrub every step visually.

---

## Scenario 3: Multi-Proxy Stealth & Burp Suite Inspection

**Goal:** Route general API reconnaissance through a dedicated corporate WireGuard SOCKS5 exit node (`socks5h://10.8.0.1:1080`) while routing targeted manual PoC probes through a local Burp Suite listener (`http://127.0.0.1:8080`), guaranteeing zero real-IP packets if either tunnel drops.

### Operator Workflow

1. **Define Named Proxy Profiles in `~/.pwnterm/config.json`**:
   ```json title="~/.pwnterm/config.json (excerpt)"
   {
     "proxyProfiles": {
       "wg-exit": {
         "url": "socks5h://${WG_SOCKS_USER}:${WG_SOCKS_PASS}@10.8.0.1:1080",
         "remoteDns": true,
         "allowedTasks": ["PWN-3"],
         "description": "Dedicated customer-whitelisted WireGuard exit"
       },
       "burp-local": {
         "url": "http://127.0.0.1:8080",
         "allowedTasks": ["PWN-3"],
         "description": "Local Burp Suite Pro listener"
       }
     }
   }
   ```
   `${WG_SOCKS_USER}` and `${WG_SOCKS_PASS}` are resolved purely in memory and stripped from every `Bash` / PTY / MCP child environment.
2. **Bind Task Default & Allowlist**:
   In the TUI, bind `PWN-3` to default through `wg-exit` while allowing `burp-local` overrides:
   ```text
   /proxy task set --default wg-exit --allow wg-exit,burp-local
   ```
3. **Per-Call Routing & Isolated Fail-Closed Circuits**:
   - Normal `Bash`, `http_request`, and `browser` sessions automatically tunnel through `wg-exit` using a task-scoped loopback listener token (`<taskID>:<randomToken>@`).
   - When the agent needs a payload visible in Burp Logger, it passes `proxy_profile: "burp-local"` on `http_request` or `traffic_replay_matrix`.
   - If `wg-exit` drops mid-scan, its profile circuit trips fail-closed immediately—no packets fall back to direct egress or to `burp-local`—until you run `/proxy profile reconnect wg-exit`.

---

## Scenario 4: Distributed Multi-Hop Internal Assessment (Zero-Key Fleet)

**Goal:** Coordinate external perimeter recon from a cloud VPS (`recon-vps`) and internal subnet verification (`10.24.0.0/16`) through an SSH-only DMZ jumpbox (`dmz-pivot`)—while keeping your LLM API keys and `platform.db` exclusively on your local MacBook.

### Operator Workflow

1. **Enroll SSH Zero-Port Jumpbox & TLS-Pinned Cloud Drone**:
   ```bash title="On Your Local Coordinator"
   # Option A: Zero-port SSH enrollment (pushes matching pwnterm binary & supervises `pwnterm drone --stdio`)
   pwnterm node add dmz-pivot --ssh operator@203.0.113.45:22 --tags internal,dmz

   # Option B: Reverse TLS 1.3 drone connecting back to self-hosted pwnterm hub
   # (On recon-vps — zero API keys, zero DB, SHA-256 cert fingerprint pinned)
   printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
     --connect wss://hub.example.test:8787 \
     --tls-fingerprint sha256:4b9e...c01a \
     --token-stdin --name recon-vps --tags external
   ```
2. **Execute Single-Hop & Two-Hop (`node` + `via`) Work**:
   - External recon runs on `node="recon-vps"`.
   - Internal checks against `10.24.0.8:6379` or `https://intranet.acme.internal` run with `node="dmz-pivot"` (or `node="internal-worker", via="dmz-pivot"`).
   - Both the Coordinator and the executing Drone independently verify the signed `RoESyncPayload` before opening any socket, logging every cross-node hop (including preflight denials) into the **Relay Audit** ledger.
3. **Monitor in Split-Pin Live CLI**:
   Open `/remote` to watch `macbook-pro`, `recon-vps`, and `dmz-pivot` streaming side-by-side in Split-Pin CLI panes while approving `[y/N/a]` prompts from one browser tab.

---

## Scenario 5: Developer Handoff & Post-Patch CI Regression (`Proof Capsule`)

**Goal:** Hand an application engineering team a reproducible proof of a verified vulnerability without sharing your test credentials, then automatically verify their fix in CI.

### Operator Workflow

1. **Export Token-Free Proof Capsule**:
   ```bash
   pwnterm proof export --finding fnd_8aaddd0ceaf7 -o capsules/fnd-bola-invoices.json
   ```
   The exported `pwnterm.proof-capsule/1` file contains role names (`org_admin`, `tenant_b_admin`, `unauth`), redacted URLs, the pinned `nc-<16hex>` negative-control URL, oracle assertions, scope/RoE hash snapshots, and `capsuleDigest`—**zero** `Authorization` headers, cookies, or response bodies.
2. **Replay Against Patched Staging Build**:
   The engineering team supplies fresh staging tokens via environment variables referenced in `roles.json` and runs:
   ```bash
   ADMIN_TOK="..." TENANT_B_TOK="..." \
     pwnterm proof replay capsules/fnd-bola-invoices.json \
       --identities-file ./roles.json \
       --task PWN-1
   ```
3. **Deterministic Exit Codes for CI Gates**:
   - Exit `0` (`PASS`): Vulnerability **still reproduces** across both agreement runs -> fail the PR!
   - Exit `10` (`FIXED`): Vulnerable cross-tenant read is now denied (`403`/`404`) while owner baseline and negative control still behave validly -> patch verified!
   - Exit `20` (`INCONCLUSIVE`), `30` (`SCOPE` mismatch), or `40` (`INVALID`/tampered capsule): surfaces configuration drift instead of silently claiming a fix.
