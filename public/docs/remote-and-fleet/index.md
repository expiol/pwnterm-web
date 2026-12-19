> Canonical HTML: https://pwnterm.sh/docs/remote-and-fleet/ | Full index: https://pwnterm.sh/llms.txt

# Web Workspace (`/remote`) & Zero-Key Distributed Fleet

PwnTerm opens **zero listening ports** by default. When an engagement grows beyond a single terminal—requiring visual Kanban issue tracking, browser human takeover, mobile/remote monitoring, or pivoting across cloud VPS nodes and internal SSH jumpboxes—you can opt into `/remote`, `pwnterm daemon`, `pwnterm hub`, and stateless `pwnterm drone` workers.

## Deployment Topologies

```text
Topology A — Local Opt-In (/remote local)
  [TUI + Coordinator] ◄── 127.0.0.1:8787 (60s single-use cookie + HMAC CSRF) ──► [Local Browser UI]

Topology B — Zero-Port SSH Fleet (pwnterm node add)
  [Your Laptop: LLM Keys + platform.db]
       │
       ├── ssh stdio (0 open ports on remote!) ──► [VPS: pwnterm drone --stdio]
       └── ssh stdio (0 open ports on remote!) ──► [DMZ Jumpbox: pwnterm drone --stdio]
                                                          └──► Internal 10.24.0.0/16

Topology C — Self-Hosted Cloud Hub (pwnterm hub + TLS 1.3 Pinning)
  [Web Browser] ── HTTPS TLS 1.3 ──► [pwnterm hub (0.0.0.0:8787, TLS 1.3)]
                                        ▲                  ▲
         Reverse WSS + SHA-256 Cert Pin │                  │ Reverse WSS + pwn_rt_ token
                        [Laptop Runtime]┘                  └[Internal Pivot Drone]
```

## Security of the Local & Remote Web Workspace

Whether launched interactively via `/remote` inside the TUI or headlessly via `pwnterm daemon` / `pwnterm hub`, the Web Workspace enforces strict origin and transport security:

- **Single-Use Loopback Bootstrap (`/remote local`)**: Opening `/remote` on `127.0.0.1` mints a 60-second single-use bootstrap token exchanged for an `HttpOnly`, `SameSite=Strict` session cookie plus a per-session HMAC-SHA256 `X-PwnTerm-CSRF` token. Any cross-origin state-changing request (`Origin` mismatch or missing CSRF header) is rejected immediately (`cross-origin state-changing request rejected`).
- **Non-Loopback TLS 1.3 Mandatory**: Binding `pwnterm daemon` or `pwnterm hub` to a non-loopback interface refuses plain HTTP by default (`--tls-auto` generates a persistent ECDSA P-256 TLS 1.3 certificate and prints its SHA-256 fingerprint, or pass `--tls-cert`/`--tls-key` and optional `--tls-client-ca` for mTLS; `--allow-cidr` restricts source IPs).
- **What the Web Workspace Provides**:
  1. **Engagement Board (`PWN-1..N`)**: Multica/Linear-style Kanban columns (`Todo`, `In Progress`, `Blocked`, `In Review`, `Done`), live sub-agent indicators, and steering bar.
  2. **Attack Surface & Asset Map**: Filterable hosts, ports, tech stacks, OpenAPI routes, and untested coverage cells.
  3. **Findings & Proof Vault**: Side-by-side verified vs candidate findings, raw redacted HTTP request/response pairs, and one-click `.zip` / report export.
  4. **Split-Pin Live CLI**: Watch multiple enrolled nodes streaming tool steps side by side, send live instructions, and resolve `[y/N/a]` tool or L3 branch approvals remotely.
  5. **Browser Workbench**: Live viewport streaming, 5-minute human takeover lease, coordinate annotations, and local JPEG screencast replay.
  6. **Language Switcher & Confirm-First Self-Update**: Instant EN / 简体中文 dropdown and one-click binary update + automatic restart (disableable via `--disable-web-update` or `PWNTERM_WEB_UPDATE=0`).

## Zero-Key Edge Workers (`pwnterm drone`)

Placing expensive frontier LLM API keys or an entire engagement SQLite database onto an exposed reconnaissance VPS or shared internal jumpbox creates unacceptable credential-theft risk if that box is inspected by another party.

`pwnterm drone` runs the **exact same `pwnterm` binary** in a **stateless, zero-credential edge mode**:

- **Zero API Keys, Zero SQLite DB**: Drones never talk to model providers and store no engagement database on disk. All LLM reasoning stays on your Coordinator.
- **Mode 1 — Zero-Port SSH Supervision (`pwnterm node add`)**:
  ```bash title="Enroll & Supervise Over Existing SSH"
  pwnterm node add kali-dmz \
    --ssh operator@10.0.4.12:22 \
    --key ~/.ssh/id_ed25519 \
    --tags dmz,internal
  ```
  The Coordinator connects over SSH, uploads the architecture-matched `pwnterm` binary if absent (skip with `--no-upload`), and supervises `pwnterm drone --stdio` over the encrypted SSH stdin/stdout pipe. **Zero ports are opened on the remote machine**, and a persistent lifetime supervisor automatically reconnects transient SSH drops.
- **Mode 2 — Reverse TLS 1.3 WebSocket (`--connect wss://...`)**:
  When an internal box cannot accept inbound SSH but can dial outbound `443`/`8787`:
  ```bash title="Mint Token on Hub & Connect Outbound from Drone"
  # On Hub: mint a revocable pwn_rt_ runtime token
  pwnterm hub --tls-auto --admin-user admin --admin-pass "$HUB_PASS" --mint-runtime-token internal-box

  # On Internal Drone: pass token via stdin (never exposed in ps/argv!) + pin TLS SHA-256 fingerprint
  printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
    --connect wss://hub.example.test:8787 \
    --tls-fingerprint sha256:8f31c4...9d2e \
    --token-stdin \
    --name internal-box \
    --tags corp-lan
  ```

## Two-Hop Pivoting (`node` + `via`) & Dual-End `relay_audit`

Tools such as `http_request`, `Bash`, `session_open`, `browser`, `Agent`, and `browser_agent` accept optional `node` and `via` parameters:

- **Single-Hop (`node="kali-dmz"`)**: Executes directly on `kali-dmz` under `kali-dmz`'s synced task RoE gateway.
- **Two-Hop Relay (`node="deep-worker", via="kali-dmz"` or `pwnterm node relay set deep-worker --via kali-dmz`)**: Tunnels traffic through `kali-dmz` into an isolated network segment.
- **Dual-End Scope Verification & `relay_audit`**:
  1. **Coordinator Preflight**: Before a single frame enters the Fleet stream, `canUseTool` evaluates the target against the active task RoE. Denied attempts immediately write a `denied` row into `relay_audit` (recording canonical source runtime ID, `via` runtime ID, target host, RoE SHA-256 hash, and denial reason).
  2. **Drone Local Enforcement**: The receiving drone re-verifies the target against its synced versioned `RoESyncPayload` before opening any local process or socket, preventing a confused or stale session from bypassing emergency `/roe stop` or time windows.

## Optional Headless Daemon & Telegram Controller

For overnight autonomous runs on a dedicated operator server, `pwnterm daemon` exposes the same guarded control API plus an optional long-polling Telegram Bot controller (`--telegram-token` + `--telegram-chat`, restricted strictly to your single authorized chat ID) and signed outbound Webhook / Feishu notifications (`pwnterm notify add`) for critical findings and L3 approval alerts.
