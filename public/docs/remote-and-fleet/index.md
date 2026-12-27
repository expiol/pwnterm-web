> Canonical HTML: https://pwnterm.sh/docs/remote-and-fleet/ | Full index: https://pwnterm.sh/llms.txt

# Web Workspace (`/remote`) & Zero-Key Distributed Fleet

PwnTerm opens **zero listening ports by default**. Opting into `/remote`, `pwnterm daemon`, `pwnterm hub`, and stateless `pwnterm drone` workers scales assessments across local browsers, cloud VPS nodes, and internal SSH jumpboxes without copying LLM API keys or `platform.db` off your coordinator.

## Local & Self-Hosted Web Workspace Security

- **Loopback `/remote local`**: Mints a 60-second single-use bootstrap token exchanged for an `HttpOnly`, `SameSite=Strict` cookie plus an HMAC-SHA256 `X-PwnTerm-CSRF` header; cross-origin state mutations are rejected.
- **Non-Loopback TLS 1.3 Mandatory**: `pwnterm daemon` and `pwnterm hub` refuse plain HTTP off-loopback (`--tls-auto` generates an ECDSA P-256 TLS 1.3 cert and prints its SHA-256 fingerprint, or supply `--tls-cert`/`--tls-key`, `--tls-client-ca` mTLS, and `--allow-cidr`).
- **Unified Views**: Kanban board (`PWN-1..N`), filterable Asset/Coverage Map, verified vs candidate Proof Vault with `.zip` export, Split-Pin multi-node Live CLI + `[y/N/a]` approvals, Browser live takeover + screencast player, EN/中文 switcher, and confirm-first binary update (`PWNTERM_WEB_UPDATE=0` disables).

## Zero-Key Edge Drones (`pwnterm drone`)

`pwnterm drone` runs the same static binary in a **stateless, zero-API-key, zero-DB** worker mode:

```bash title="Mode 1 — Zero-Port SSH Supervision (0 Remote Listening Ports)"
# Uploads matching binary if missing (--no-upload skips) & supervises `pwnterm drone --stdio` over SSH
pwnterm node add kali-dmz --ssh operator@10.0.4.12:22 --key ~/.ssh/id_ed25519 --tags dmz,internal
```

```bash title="Mode 2 — Outbound Reverse TLS 1.3 WebSocket to Hub"
# On Hub: mint revocable pwn_rt_ token
pwnterm hub --tls-auto --admin-user admin --admin-pass "$HUB_PASS" --mint-runtime-token internal-box

# On Drone: pass token via stdin (never argv) + pin Hub SHA-256 TLS cert fingerprint
printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
  --connect wss://hub.example.test:8787 \
  --tls-fingerprint sha256:8f31c4...9d2e \
  --token-stdin --name internal-box --tags corp-lan
```

## Two-Hop Pivoting (`node` + `via`) & Dual-End `relay_audit`

Pass `node="kali-dmz"` (single-hop) or `node="deep-worker", via="kali-dmz"` / `pwnterm node relay set` (two-hop) on `http_request`, `Bash`, `session_open`, `browser`, `Agent`, or `browser_agent`:

1. **Coordinator Preflight**: Evaluates active task RoE before sending frames; denials log immediately to `relay_audit` with source/via IDs, target, and RoE SHA-256 hash.
2. **Drone Local Enforcement**: The drone re-verifies its synced `RoESyncPayload` (scope, time window, expiry, `/roe stop`) before opening any local process or socket.

For headless servers, `pwnterm daemon` also supports single-chat Telegram control (`--telegram-token` + `--telegram-chat`) and signed Webhook/Feishu alerts (`pwnterm notify add`).
