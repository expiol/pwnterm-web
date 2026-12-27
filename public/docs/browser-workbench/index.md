> Canonical HTML: https://pwnterm.sh/docs/browser-workbench/ | Full index: https://pwnterm.sh/llms.txt

# Controlled Browser Workbench & Zero-MITM Capture

External Playwright/Puppeteer MCP servers bypass your proxy rules, miss `HttpOnly` auth sync, and require awkward CA certs to inspect HTTPS traffic. PwnTerm ships a **pure-Go CDP Controlled Browser** (`browser` + `browser_agent`) wired directly into the Egress Scope Gateway, SQLite `TrafficStore`, and `/remote` Web Workspace.

## Gateway-Bound Chrome & Zero-MITM CDP HTTPS Capture

1. **Forced Egress Gateway**: Chrome launches with an isolated `0700` profile pointed at a task-bound loopback Egress Gateway (`--proxy-bypass-list=<-loopback>`) and optional `proxy_profile`. Out-of-scope redirects, third-party scripts, and `169.254.169.254` probes are blocked at the socket layer; empty-scope tasks fail closed.
2. **Zero-MITM HTTPS Traffic Ingestion**: Via CDP network and `ExtraInfo` wire events, PwnTerm automatically captures scoped HTTP **and HTTPS** requests, responses, and headers directly into `platform.db` (`traffic` + FTS5 `trigram` `traffic_fts` + CAS binary spill)—**zero custom CA certificates or TLS MITM needed**. Captured browser API calls are immediately searchable via `traffic_search`, diffable via `openapi_diff`, and graphable via `id_flow_graph`.
3. **RFC-6265 Session Sync (`identity_session`)**: `identity_session(action="sync_from_browser")` imports CDP cookies (including `HttpOnly`) with strict RFC-6265 host/domain/path isolation into named `identities`, runs canary liveness probes, and replays renewal macros when tokens expire.

## `browser` Action Summary (Loaded via `ToolSearch`)

| Group | Actions | Key Capabilities & Safeguards |
| --- | --- | --- |
| **Lifecycle & Profiles** | `open`, `close`, `profiles`, `profile_delete` | Persistent `0700` profiles (`~/.pwnterm/browser-profiles/<name>`), `headed` override, `proxy_profile`, remote `node`/`via`. |
| **Observe & Navigate** | `navigate`, `snapshot`, `dom`, `wait`, `scroll`, `screenshot` | `45s` nav / `20s` action caps; `snapshot` returns visible text + actionable CSS selectors; `screenshot` records `TrustTarget` PNG evidence. |
| **Interact & Tabs** | `click`, `type`, `press`, `evaluate`, `dialog`, `tabs`, `new_tab`, `switch_tab`, `close_tab` | Smart `type` fallback to first visible editable input; bounded `evaluate` (`controlled_poc`); multi-tab management. |
| **State, HAR & Files** | `storage`, `cookies`, `cookie_set`, `cookie_delete`, `console*`, `har*`, `upload`, `download*`, `annotations` | Up to 512 CDP `HttpOnly` cookies, redacted HAR/console logs, symlink-guarded uploads/downloads, and `/remote` coordinate pins. |

For multi-step UI exploration, delegate via **`browser_agent`** (inherits task RoE, `ProxyProfile`, and `node`/`via`, foreground or `background: true`).

## Web Human Takeover, Screencast & Remote Drones

- **5-Minute Takeover Lease (`/remote`)**: Click **Take Control** in the Web Browser tab to complete SSO/WebAuthn MFA live (`~1 fps` `no-store` stream); concurrent agent `browser` actions block deterministically until you release control or the 5-minute lease expires.
- **Coordinate Annotations & Screencast Ring**: Drop `(x, y)` pins for the agent, scrub the 500-event secret-scrubbed timeline, and replay the local 300-frame (`5 min` / `20 MiB`) JPEG screencast (`PWNTERM_BROWSER_RECORDING=0` disables).
- **Remote Drone Parity**: Passing `node` / `via` launches Chrome on a zero-key `pwnterm drone` with task-isolated profiles, 8 MiB RPC file transfer, live Web takeover, and automatic `TrafficBuffer` draining back to the Coordinator's `platform.db`.
