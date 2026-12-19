> Canonical HTML: https://pwnterm.sh/docs/egress-and-proxies/ | Full index: https://pwnterm.sh/llms.txt

# Rules of Engagement, Target Gate & Proxy Profiles

In authorized penetration testing, sending even a single packet to an out-of-scope host or leaking the operator's real residential/corporate IP when a VPN or SOCKS5 tunnel drops is an engagement-ending incident. Coding agents rely on shell `HTTP_PROXY` environment variables that child processes frequently ignore or bypass. PwnTerm enforces scope, wildcard approvals, and proxy routing inside its Go socket gateway (`internal/egress`).

## Multi-Layer Egress Pipeline

Every outbound tool connection passes through four sequential gates before a TCP/TLS socket is established:

```text
Tool Call (http_request / replay_matrix / run_oracle / WebFetch / Bash / PTY / Chrome / MCP)
   │
   ▼
[1. RoE & ScopePolicy Gate] ──► Checks active RoE kill-switch, time window, expiry,
   │                            allowed hosts/CIDRs, allowed ports, excluded URL paths
   ▼
[2. Wildcard Target Gate]   ──► If host matched via wildcard (*.acme.test) and gate is on:
   │                            requires status == "approved" in target_approvals
   ▼
[3. DNS & IP Dial Guard]    ──► Local DNS + ValidateDialIP blocks 169.254.169.254, link-local,
   │                            and unexpected private/loopback rebinding (unless remoteDns/socks5h)
   ▼
[4. Proxy Router / Circuit] ──► Routes via resolved v3.2 ProxyProfile or global /proxy.
                                If upstream fails -> FAIL-CLOSED (zero direct fallback!)
```

## Rules of Engagement (`RoE`)

A task's Rules of Engagement (`--roe <file.yaml|json>` or `/roe`) is an **immutable, versioned, SHA-256-hashed policy** persisted in `roe_versions`.

- **No Permanent Hardcoding, Operator-Ratified Authority**: Destructive actions, stress/DoS checks, or production write methods are denied by default unless explicitly permitted in the operator-ratified RoE and confirmed at approval time.
- **Model Can Propose, Only Operator Ratifies**: The agent can call `propose_roe` to draft scope or policy adjustments based on user instructions, but changes take effect only after explicit operator ratification, which mints a new immutable RoE version and SHA-256 hash.
- **Instant Explainability & Emergency Stop**:
  ```text title="TUI /roe Commands"
  /roe show                              # Display active RoE version and SHA-256 hash
  /roe history                           # List immutable RoE version history
  /roe explain https://api.acme.test:8443/v1/admin/purge
  /roe stop                              # Engage emergency kill-switch immediately
  /roe resume                            # Clear emergency kill-switch
  ```
- **Synced Across Drones**: When work runs on a remote `pwnterm drone` (including remote browser sessions), `RoESyncPayload` pushes the full versioned RoE so time-window, expiry, forbidden-system, and kill-switch checks execute locally on the drone before dialing.

## Wildcard Target Gate (`target_approvals`)

Wildcard scopes (`*.acme.test`) are standard in bug bounty and red-team assessments, yet subdomain enumeration routinely uncovers fragile third-party SaaS CNAMEs, honeymoon traps, or legacy production billing boxes (`pci-prod.acme.test`) that should not be probed automatically.

When `target_gate_enabled` is active on a task:

1. **Exact Includes Auto-Approve**: Hosts explicitly listed in `include` (e.g., `api.acme.test`) are immediately approved.
2. **Wildcard Discoveries Queue as `pending`**: Newly discovered hosts matching `*.acme.test` enter `target_approvals` with status `pending`. Both the Egress Gateway and the autonomous Hypothesis Scheduler hold traffic to pending hosts.
3. **Sticky Operator Decisions**:
   ```bash title="Operator-Only Target Gate Controls"
   pwnterm target list --task PWN-1
   pwnterm target approve sso-staging.acme.test --task PWN-1
   pwnterm target deny pci-prod.acme.test --task PWN-1   # Sticky: rediscovery never re-approves
   ```
   Inside the TUI, use `/targets` (or `/target approve <host>`). Approving a discovered host unlocks it within the existing wildcard scope—it never widens scope beyond the task's RoE.

## Global Pinned Proxy & Fail-Closed Kill-Switch

For single-tunnel sessions (`--proxy socks5://127.0.0.1:1080` or `/proxy custom`):

- All tool traffic routes through the local loopback egress gateway into the pinned upstream proxy.
- Pass `--proxy-llm` (or `/proxy llm toggle`) to also force Model API requests (DeepSeek, OpenAI, Anthropic, etc.) through the pinned proxy.
- **Disconnect Kill-Switch (`handleProxyDisconnect`)**: If the global pinned proxy drops or fails health probes, PwnTerm immediately severs active connections, locks direct egress fail-closed, pauses active autonomous tasks, and wipes transient scratchpad state until you restore the tunnel and run `/proxy reconnect` (or explicitly `/proxy clear`).

## Named Proxy Profiles (`v3.2+`)

Real assessments often need **multiple concurrent egress routes**—for example, a customer-whitelisted WireGuard SOCKS5 exit for general scanning and a local Burp Suite HTTP listener for selective PoC inspection, or distinct proxy exits for different concurrent sub-agent tasks.

### Defining Profiles in `~/.pwnterm/config.json`

Proxy profiles are defined exclusively by the operator in `~/.pwnterm/config.json` (`0600`). The LLM never sees raw proxy URLs or credentials and can only reference a profile by its `id`:

```json title="~/.pwnterm/config.json"
{
  "version": 2,
  "proxyProfiles": {
    "corp-exit": {
      "url": "socks5h://${CORP_PROXY_USER}:${CORP_PROXY_PASS}@10.99.0.2:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1", "PWN-4"],
      "description": "Whitelisted exit node with remote DNS resolution"
    },
    "burp": {
      "url": "http://127.0.0.1:8080",
      "description": "Local Burp Suite inspection proxy"
    }
  }
}
```

### Security & Isolation Invariants of `egress.ProfileRouter`

| Mechanism | How PwnTerm Enforces It |
| --- | --- |
| **Route Resolution Priority** | `Tool call proxy_profile override` **>** `Agent / browser_agent run inheritance` **>** `Task defaultProxyProfile` **>** `Global /proxy`. |
| **Memory-Only `${ENV}` Secrets** | `${CORP_PROXY_USER}` and `${CORP_PROXY_PASS}` resolve in memory at config load time; those env variable names are **stripped** from every `Bash`, `session_open`, and MCP child environment so `env` or `/proc` dumps inside shell tools cannot leak proxy passwords. |
| **Task-Scoped Loopback Auth Tokens** | For `Bash` (`curl`, Python, Go tools) and `session_open` (including per-pane `tmux` `env` wrappers), `ProfileRouter` issues a random server-side token `<taskID>:<token>@127.0.0.1:<port>`. The gateway maps the token—never trusting client-supplied usernames—back to the exact run task's `ScopePolicy`, `RoE`, and `TrafficStore`. |
| **Shared Scope & WAF Guards** | Switching `proxy_profile` shares the task's `ScopePolicy`, `RoE`, Target Gate, and WAF cooldown state. A profile switch can **never** bypass scope exclusions or rate limits. |
| **Isolated Fail-Closed Circuits** | If `burp` is closed, calls using `proxy_profile="burp"` fail closed immediately without falling back to `corp-exit` or direct egress—and without tripping the global kill-switch or wiping unrelated tasks. Conversely, if the **global** `/proxy` kill-switch is locked, every profile route is also denied until global unlock. |
| **Interactive-Only Policy Mutation** | Binding `defaultProxyProfile` or widening `allowedProxyProfiles` (`/proxy task set` or `configure_engagement`) always requires live interactive confirmation; `--yes`, `AutoApprove`, and `bypassPermissions` cannot widen a task's proxy allowlist. |
| **Session & Browser Revocation Checks** | `browser(action="open")` reusing an existing Chrome session and `session_send` writing to a persistent PTY both re-validate the session's bound `ProxyProfile` against the current task allowlist on every call. |

### Supported Tools & TUI Commands

Tools accepting additive `proxy_profile: "<id>"`:
- `http_request`, `traffic_replay_matrix`, `WebFetch`
- `Bash`, `session_open` (persists onto the PTY/tmux session)
- `browser` (on `action="open"`, persists for the lifetime of that browser session)
- `Agent` and `browser_agent` (inherited automatically by all child tool calls unless overridden by another allowlisted profile)

> [!WARNING]
> Passing `proxy_profile` alongside remote Fleet `node` or `via` parameters returns an explicit validation error (a task `DefaultProxyProfile` is automatically suppressed for remote `node`/`via` calls so Fleet operations continue seamlessly under the drone's own gateway).

```text title="Managing Proxy Profiles in TUI"
/proxy profiles                                        # List configured profiles & circuit status (zero secrets)
/proxy task show                                       # Show active task's default & allowed profiles
/proxy task set --default corp-exit --allow corp-exit,burp
/proxy profile reconnect burp                          # Re-probe upstream & unlock profile + browser gateways
/proxy task clear                                      # Clear task-level proxy bindings
```
