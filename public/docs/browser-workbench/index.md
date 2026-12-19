> Canonical HTML: https://pwnterm.sh/docs/browser-workbench/ | Full index: https://pwnterm.sh/llms.txt

# Controlled Browser Workbench

Modern web applications rely on client-side routing, GraphQL/fetch interceptors, short-lived CSRF tokens, OAuth2 PKCE redirects, and hardware MFA flows that raw HTTP clients cannot navigate alone. At the same time, plugging an external Playwright or Puppeteer MCP server into an LLM agent bypasses your scope rules and leaks your real IP.

PwnTerm includes a **native pure-Go Chrome DevTools Protocol (CDP) Controlled Browser** (`internal/browser`, built on `chromedp`) wired directly into the Egress Scope Gateway, Proof Vault, `/remote` Web Workspace, and zero-key `pwnterm drone` fleet.

## Gateway-Bound Browser Architecture

When `browser(action="open")` launches Chrome/Chromium:

1. **Forced Loopback Egress Proxy**: Chrome starts with an isolated profile directory (`0700`) pointed at a task-bound loopback Egress Gateway listener, including `--proxy-bypass-list=<-loopback>` so even page scripts attempting `fetch("http://127.0.0.1:...")` or `302` redirects to out-of-scope hosts/cloud metadata IPs are intercepted and blocked by PwnTerm's `ScopePolicy` and `RoE`.
2. **Proxy Profile Pinning**: Passing `proxy_profile: "corp-exit"` on `open` binds a dedicated per-session gateway for the lifetime of that browser session. Reusing an open session re-validates the profile against the task's `allowedProxyProfiles` on every call.
3. **Bounded Timeouts & Smart Selectors**: Navigation caps at `45s` and interactions at `20s`. `snapshot` extracts both accessibility text and bounded interactive `elements` with usable CSS selectors; hidden legacy inputs return fast actionable errors, and `type` with an omitted/stale selector automatically falls back to the first visible editable control (`fallback: true`).

## Complete `browser` Tool Action Reference

The `browser` tool is loaded on demand via `ToolSearch` (or delegated at high level via `browser_agent`):

| Category | Actions | Behavior & Security Boundaries |
| --- | --- | --- |
| **Session & Profile Lifecycle** | `open`, `close`, `profiles`, `profile_delete` | `open` accepts `url`, `profile` (`[a-z0-9_-]{1,64}` under `~/.pwnterm/browser-profiles/`, `0700`, symlink-guarded), `headed` (`bool` override of `PWNTERM_BROWSER_HEADED`), `proxy_profile`, `dialog_auto_dismiss`, and remote `node`/`via`. `profiles` lists names/active state (never cookie values); `profile_delete` requires operator confirmation and refuses active profiles. |
| **Navigation & DOM Observation** | `navigate`, `snapshot`, `dom`, `wait`, `scroll`, `screenshot` | `snapshot` returns visible text + interactive `elements` + dialog history; `dom` returns bounded HTML for selector crafting; `screenshot` saves full-page/viewport PNGs directly as task artifacts + `TrustTarget` `screenshot` Evidence. |
| **Page Interaction** | `click`, `type`, `press`, `evaluate`, `dialog` | `click` / `type` / `press` (`Enter`, `Tab`, `Escape`, `Backspace`, `Delete`, `Arrow*`); `evaluate` runs bounded JS expressions (classified `controlled_poc` under RoE); `dialog` auto-dismisses by default or accepts/prompts one-shot dialogs. |
| **Multi-Tab Control** | `tabs`, `new_tab`, `switch_tab`, `close_tab` | Stable tab IDs (`tab-1`, `tab-2`, ...), active-tab targeting, and last-tab-close protection. |
| **Session State & Cookies** | `storage`, `cookies`, `cookie_set`, `cookie_delete` | `storage` dumps page-visible `localStorage`/`sessionStorage`; `cookies` uses CDP to export/set/delete up to 512 cookies **including `HttpOnly` session cookies** (without echoing raw secret values into public timelines) for seamless sync into `upsert_identity`. |
| **Telemetry & Files** | `console`, `console_clear`, `har`, `har_clear`, `upload`, `download`, `downloads`, `download_wait` | Captures console errors/logs and redacted HAR network summaries; `upload` validates paths (≤8 files, ≤64 MiB local / ≤8 MiB remote RPC, workspace symlink guard + permission prompt); `download` persists files into isolated session dirs and optional task `file` Evidence. |
| **Collaboration** | `annotations` | Reads up to 200 operator pins/notes (`≤4 KiB` each, normalized `(x, y)` viewport coordinates + URL/title context) dropped in the `/remote` Web UI. |

## High-Level Delegation: `browser_agent`

For multi-step browser investigations (such as *"Map every settings tab in `https://app.acme.test`, test role-restricted UI buttons, and capture screenshot evidence"*), the main agent can invoke `browser_agent`:

- Synthesizes a browser-first sub-agent sharing the parent task's `RoE`, `ProxyProfile` inheritance, model configuration, and SQLite evidence store.
- Supports `start_url`, foreground or `background: true` execution, and remote `node` / `via` drone execution.

## Web Workspace Live View, Human Takeover & Screencast Replay

Open `/remote` (or `pwnterm hub`) and select the **Browser** workspace to collaborate live with the agent:

1. **Authenticated Live Viewport (`~1 fps`, `no-store`)**: Streams live session thumbnails and active URL/title metadata for both local and remote Fleet browser sessions (`GET /api/v1/browser/sessions` & `/{id}/frame`).
2. **5-Minute Operator Takeover Lease (`Take Control` / `Release Control`)**:
   - Clicking **Take Control** acquires an expiring 5-minute operator lease (`POST .../control`).
   - While your lease is active, you can click directly on the live viewport, type text, send special keys (`Enter`, `Tab`, `Esc`, arrows), and scroll (`POST .../input`).
   - Any concurrent agent `browser` page action or `close` is deterministically **blocked** while you hold control, preventing the agent from navigating away mid-MFA! Lease expiry automatically releases control; agent attempts never extend your lease.
3. **Visual Coordinate Annotations & 500-Event Safe Timeline**:
   - Pin notes directly onto `(x, y)` coordinates of the page (`POST .../annotations`); the agent reads them via `browser(action="annotations")`.
   - Every browser action, lease change, operator click, and screenshot thumbnail records into a 500-event privacy-scrubbed timeline (typed passwords, cookie values, and `evaluate` outputs are never written into timeline summaries).
4. **Local Screencast Ring & Scrub Player**:
   - Local active tabs automatically record via CDP `Page.startScreencast` (`JPEG q60`, `≤1280×900`) into a bounded in-memory ring buffer (`300 frames` / `5 minutes` / `20 MiB`, disable via `PWNTERM_BROWSER_RECORDING=0`).
   - Play, pause, frame-step, or click any timeline event in the Web UI to jump directly to the nearest recorded frame.

## Remote Browser Sessions on Zero-Key Drones

Passing `node: "dmz-pivot"` (or `node` + `via`) to `browser(action="open")` launches Chrome **on the remote drone** with full v3.1+ action parity (`press`, `dialog`, `console`, `har`, `upload`/`download` up to 8 files / 8 MiB over RPC, named per-task profiles `<root>/tasks/<sha256(taskID)[:32]>/<name>`, Web UI live takeover, annotations, and timeline).

Plain-HTTP exchanges traversing a node-only drone's browser gateway buffer in a bounded 128-record `TrafficBuffer` and drain automatically back into the Coordinator's `platform.db` (`traffic` table with `source = "remote_browser"`) on every action and session close.
