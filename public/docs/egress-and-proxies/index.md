> Canonical HTML: https://pwnterm.sh/docs/egress-and-proxies/ | Full index: https://pwnterm.sh/llms.txt

# Rules of Engagement, Target Gate & Proxy Profiles

Leaking a single packet outside scope or exposing your real IP when a tunnel drops can end an engagement. Instead of fragile `HTTP_PROXY` shell variables, PwnTerm enforces scope, wildcard gates, drift alerts, and proxy kill-switches inside its Go socket gateway (`internal/egress`).

## 4-Stage Outbound Socket Pipeline

Every outbound tool socket (`http_request`, `raw_http_request`, `http_race_probe`, `ws_probe`, `oast_poll`, `traffic_replay_matrix`, `run_oracle`, `WebFetch`, `Bash`, PTYs, Chrome, and MCP) passes four checks before connecting:

1. **RoE & Scope Gate**: Verifies kill-switch state, time window, expiry, allowed hosts/CIDRs/ports, and excluded path prefixes (`!api.acme.test/admin/*`), even after `request_mutator` transforms (`validateMutatedTargetURL`).
2. **Wildcard Target Gate**: Holds newly discovered subdomains matching wildcard scopes (`*.acme.test`) in `target_approvals` (`pending`) until operator approval.
3. **DNS & Metadata Guard (`ValidateDialIP`)**: Blocks cloud metadata (`169.254.169.254`), link-local, and unexpected loopback/private DNS rebinding unless `remoteDns: true` or `socks5h://` is active.
4. **Fail-Closed Proxy Router**: Dials through the bound `ProxyProfile` or global `/proxy` with **zero direct-IP fallback** on failure.

## Versioned RoE, Target Gate & Scope-Drift Detection

- **Immutable Versioned RoE (`--roe` / `/roe`)**: Operator-ratified policies store an immutable version and SHA-256 hash in `roe_versions` and sync to remote drones via `RoESyncPayload`. Models may draft updates via `propose_roe`, but only operator ratification activates them.
  ```text title="TUI RoE & Target Gate Controls"
  /roe show | history | explain https://api.acme.test/v1/admin/purge | stop | resume
  /targets list | approve sso-staging.acme.test | deny pci-prod.acme.test
  ```
- **Sliding-Window Scope-Drift Detection**: Every blocked attempt (scope, RoE, kill-switch, WAF) feeds a sliding-window scorer across distinct hosts and `/24` subnets (default: 8 blocks across 5 hosts and 2 subnets, 15m cooldown). When tripped, PwnTerm alerts the operator to review RoE alignment—**it never auto-widens scope**.

## Global Proxy Kill-Switch & Named `ProxyProfiles`

For single-tunnel sessions (`--proxy socks5://127.0.0.1:1080`, add `--proxy-llm` to tunnel LLM API calls), any upstream drop immediately severs active sockets, locks egress fail-closed, pauses autonomous runs, and wipes scratchpad state until `/proxy reconnect`.

For multi-tunnel setups (e.g., a WireGuard SOCKS5 exit plus local Burp Suite), define named `proxyProfiles` in `~/.pwnterm/config.json` (`0600`):

```json title="~/.pwnterm/config.json (excerpt)"
{
  "proxyProfiles": {
    "corp-exit": {
      "url": "socks5h://${CORP_PROXY_USER}:${CORP_PROXY_PASS}@10.99.0.2:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1"]
    },
    "burp": { "url": "http://127.0.0.1:8080" }
  }
}
```

### `ProfileRouter` Security Invariants

| Invariant | Enforcement |
| --- | --- |
| **Resolution Order** | `Tool proxy_profile` **>** `Agent / browser_agent inheritance` **>** `Task defaultProxyProfile` **>** `Global /proxy`. |
| **Memory-Only `${ENV}` Secrets** | Proxy credentials resolve in memory and are stripped from all `Bash`, PTY, and MCP child environments. |
| **Task-Scoped Loopback Tokens** | Shell/PTY listeners authenticate via server-minted `<taskID>:<token>@127.0.0.1:<port>` tokens mapped back to the exact task's RoE and `TrafficStore`. |
| **Isolated Fail-Closed Circuits** | A down profile fails closed without falling back to other profiles or direct egress; a locked global `/proxy` denies all profile routes. |
| **Interactive-Only Allowlists** | `/proxy task set --default corp-exit --allow corp-exit,burp` always requires live interactive confirmation (`--yes` / `bypassPermissions` cannot widen it). |
