> Canonical HTML: https://pwnterm.sh/docs/plugins-overview/ | Full index: https://pwnterm.sh/llms.txt

# Plugin Platform Architecture & Real Plugin Setup (`v3.5.1`)

PwnTerm's plugin platform (`v3.3`–`v3.5.1`, `internal/plugin`) lets teams extend PwnTerm with tactical playbooks, report templates, read-only MCP knowledge/recon adapters, and approval-gated C2 bridges (MITRE Caldera, Sliver, custom)—**without** opening the supply-chain and prompt-injection holes common in unconstrained plugin marketplaces. Core PwnTerm works without any plugin; everything on this page is optional.

## Core Security Principles

1. **Operator-Approved Mutation (No Silent Model Install)**: the operator controls install, enable, remove, and per-task grants. The model can read-only search the catalog (`plugin_search`) and **propose** installing one bundled first-party plugin (`plugin_install`), but every proposal shows a live interactive approval card and proceeds only when the operator types `y`. `--yes`, `AutoApprove`, `bypassPermissions`, non-interactive/print/JSON/daemon runs, sub-agents and plan mode cannot bypass it; an approved request is bound to a one-shot 2-minute ticket. The model never supplies secrets and cannot enable/remove plugins or widen `allowedPlugins` outside that approved flow. Model `Bash` calls to `pwnterm plugin ...` remain blocked by the agent sentinel (`internal/plugin/agentguard.go`).
2. **No Auto-Upgrade, No Remote Marketplace, No Install Hooks**: packages are immutable, SHA-256-pinned snapshots extracted into `~/.pwnterm/plugins/packages/<id>/<version>/` and recorded in an atomic `0600` `~/.pwnterm/plugin-lock.json`. Installing a plugin executes **zero** post-install scripts.
3. **Mandatory Signatures for Executable Kinds**: content packs (`playbook`, `report`) require a mandatory SHA-256 pin. Executable kinds (`stdio-mcp`, `http-mcp`, `c2-adapter`) require a verified cryptographic detached signature (Ed25519 / minisign); `--pubkey` operator keys and compiled-in official keys are both accepted trust sources.
4. **Mandatory OS Kernel Sandbox for Third-Party Binaries**: any plugin with `entrypoint.type = "binary"` executes **exclusively** inside macOS Seatbelt (`/usr/bin/sandbox-exec`) or Linux `bubblewrap` (`bwrap`). If no kernel sandbox backend is usable, launch fails closed.
5. **Operator-Owned Secrets**: API keys and tokens are entered only by the operator (`plugin setup` hidden prompt or `/plugin secret set`), stored in `~/.pwnterm/plugin-env/<id>.env` (`0600` file, `0700` directory; atomic and symlink-safe), and injected only into manifest-declared `env:` references. Values never enter the manifest, lockfile, audit log, doctor output, or the model context.

## The Four-Layer Authorization Gate

Before any plugin content loads or any adapter tool executes during a turn, four independent checks must pass:

```text
[Layer 1: Installed & Lockfile Verified]
   SHA-256 manifest/file/archive hashes + Ed25519 signature match plugin-lock.json
        │
        ▼
[Layer 2: Globally Enabled]
   Operator has enabled the plugin (`plugin enable` / `plugin use` / `plugin add` /
   `plugin setup`, or an operator-approved `plugin_install`)
        │
        ▼
[Layer 3: Bidirectional Task Grant]
   Task's `allowedPlugins` contains <plugin-id> (respecting `TaskRestricted`)
   AND plugin's `allowedTasks` (if restricted) permits <task-id>
        │
        ▼
[Layer 4: Per-Call Runtime Policy]
   • MCP: readOnly=true only, scopeArgs pass Target Gate & Egress Proxy kill-switch
   • C2:  read lists task-authorized; c2_task_execute / c2_task_stop require live
          interactive per-call operator approval ticket (never auto-approved!)
```

## Bundled First-Party Plugins (5 Real Integrations)

Every `pwnterm` binary embeds five real first-party plugin packages—no repository clone or internet connection is required to see the catalog or install the offline ones:

| ID | Kind | What It Does | Requirements |
| --- | --- | --- | --- |
| **`c2-caldera`** | `c2-adapter` | MITRE Caldera REST API v2 bridge (`/api/v2/agents`, abilities, operations; `command_kind=shell\|ability`). | Your Caldera URL + `CALDERA_API_KEY`; `plugin setup` rewrites the network allowlist to your endpoint. |
| **`c2-sliver`** | `c2-adapter` | Validates a real Sliver operator `.cfg` in memory (never logs keys) and talks to an operator-run HTTP/JSON Sliver bridge. | Your `.cfg` + bridge URL (+ optional `SLIVER_BRIDGE_TOKEN`); `plugin setup` rewrites the network allowlist. Native Sliver gRPC is not bundled. |
| **`mcp-cve-kb`** | `stdio-mcp` | Bundled offline CVE lookup/search fixture (`mcp__mcp-cve-kb__lookup-cve`, `mcp__mcp-cve-kb__search-cves`); undeclared server tools are dropped. Small offline fixture, not a live CVE feed. | None (builtin stdio). |
| **`playbook-authz-review`** | `playbook` | Example IDOR/BOLA privilege-boundary methodology loaded on demand as `plugin:playbook-authz-review`. | None (read-only content pack). |
| **`report-executive-brief`** | `report` | Safe placeholder-only executive brief template rendered by the operator via `pwnterm plugin render` (no script execution). | None (operator CLI render). |

> [!NOTE]
> Internal test-only adapters used by PwnTerm's own E2E suite are hidden from the catalog, help, completions and agent tool descriptions; they cannot be installed through normal commands.

## Real C2 Setup + Operator Secret Store (`v3.5.1`)

Configure a real C2 integration in one operator command; secrets are prompted for and stored securely, never written to the manifest or logs:

```bash title="Configure + install + enable + authorize a real C2 adapter"
# Caldera: asks for the Caldera URL (if omitted) and the API key via hidden prompt
pwnterm plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1

# Sliver: your operator .cfg + your HTTP/JSON bridge
pwnterm plugin setup c2-sliver --config ~/sliver.cfg --bridge-url https://bridge.example:8443 --task PWN-1
```

`plugin setup` then:

1. validates the URL/config (https for non-loopback, loopback http allowed; no credentials/query/fragment; metadata/link-local rejected; Sliver `.cfg` JSON + PEM validated);
2. derives `permissions.network` = `host:port`, rewrites the bundled manifest and signs it with your local operator key (`~/.pwnterm/plugin-keys/default.key`, auto-created once; `official=false`);
3. installs through `Store.Install`, enables, and (with `--task`) authorizes the task; same config is idempotent, a different config is refused until you `plugin remove`;
4. stores the API key/bridge token (and URL/config path) in the operator env store, prints the available tools and `doctor` next step.

Useful flags: `--dry-run` (validate + plan, writes nothing), `--no-store` (do not write the env file; prints export hints; warns if an older stored file remains), `--api-key-env <VAR>` / `--api-key-stdin`, `--bridge-token-env <VAR>` / `--bridge-token-stdin`, `--key <name|path>`.

```text title="Operator plugin-env secret store"
~/.pwnterm/plugin-env/<id>.env     # 0600 (dir 0700), atomic, symlink-safe
```

- Only manifest-declared `permissions.secrets` (`env:VAR`) names are stored/injected; process environment variables take precedence over stored values.
- `plugin remove` deletes the plugin's env file; `/plugin secret clear <id> [VAR]` clears explicitly.
- `pwnterm plugin secret set|clear|list <id> ...` (TUI: `/plugin secret set|clear|list`); `set` uses a hidden prompt or `--stdin` for scripts; `list` shows names + `set (env)` / `set (stored, hidden)` / `not set` only.
- `plugin doctor` shows `set (stored, hidden)` / `set (env)` / `not set` and never prints values.
- `http-mcp` plugins cannot declare `env:` secrets today (no header-injection mapping exists); PwnTerm rejects that manifest instead of falsely reporting readiness.

## Bundled Add & Custom Plugin Use

```bash title="Bundled first-party plugins (offline)"
pwnterm plugin catalog
pwnterm plugin add mcp-cve-kb --task PWN-1 --dry-run
pwnterm plugin add mcp-cve-kb --task PWN-1
```

`plugin add` installs a bundled first-party package, enables it, and optionally allows the task; it uses the persistent local operator key (auto-created `default`; `official=false`) and still runs full `Store.Install`/signature/lockfile verification. `c2-caldera`/`c2-sliver` must use `plugin setup` (they need your real endpoint/config).

For your own plugin directory, `.zip`, or signed single-file `.pwnterm-plugin` bundle:

```bash title="Dry-run, then verify + install + enable + authorize"
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1
```

> [!TIP]
> A bundle signed by a key in your local keyring (`~/.pwnterm/plugin-keys/`) is trusted automatically. For executable bundles signed by an external teammate's key, pass `--pubkey ./teammate.pub` (and optional `--sha256 <digest>`) to pin trust explicitly. Unknown executable signers are rejected; content packs print the fingerprint.

## Agent-Assisted Discovery + Operator-Approved Install (`v3.5.1`)

When the user asks for a capability the core tools do not cover, the agent can search the plugin catalog and propose the right real integration:

- **`plugin_search`** (`read-only`, resident, main + sub-agents): searches the real bundled catalog plus installed plugins by capability/keyword (`caldera`, `sliver`, `c2`, `cve`, `mcp`, `playbook`, `report`, ...). Returns id, kind, requirements, capabilities, installed/enabled state, fresh task authorization for the executing task, secret env **names** with set/missing state (never values), and `can_install`/next commands. Hidden test adapters and arbitrary bundles are never returned.
- **`plugin_install`** (main agent only, discovered via `ToolSearch "plugin_install"`): lets the agent **propose** installing one bundled first-party plugin for a task (`mcp-cve-kb`, playbook/report packs, or `c2-caldera` with `url` / `c2-sliver` with `config` + `bridge_url`). Before the approval card, PwnTerm checks the task's RoE (kill-switch, expiry, explicit `local_admin` deny) and adds taint/injection warnings; non-interactive/print/JSON/daemon/sub-agent/plan runs are denied **before** any config file is read. The card shows plugin id/version/kind, bundled source + SHA-256, permissions/network/secret names, task, URL/config/bridge URL and the action (install + enable + task allow). Only a live operator `y` proceeds; the approval is a one-shot 2-minute ticket bound to the exact request. `--yes`/AutoApprove/bypassPermissions cannot bypass it. The model never supplies API keys/tokens; a missing required secret returns the exact `/plugin secret set <id> <VAR>` command for the operator. C2 `execute`/`stop` still requires its own per-call approval.

Example conversation:

```text
User: I want to connect Caldera as my C2.
Agent: [plugin_search query="caldera"] finds c2-caldera. It needs your Caldera URL + API key.
Agent: [plugin_install {id:"c2-caldera", url:"https://caldera.example:8443", task:"PWN-1"}]
Operator: [approval card] y
Agent: Installed + authorized. Please run: /plugin secret set c2-caldera CALDERA_API_KEY
User: [types hidden secret in /plugin secret set]
Agent: [c2_list_sessions] ... then c2_task_execute asks for live approval.
```

## Interactive TUI `/plugin` Commands

```text title="TUI /plugin quick reference"
/plugin                         # core-ready status + real integration entry points (no demo list)
/plugin catalog                 # bundled first-party plugins, requirements, add/setup command
/plugin add mcp-cve-kb --task PWN-1
/plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1
/plugin secret set c2-caldera CALDERA_API_KEY
/plugin secret list c2-caldera
/plugin use <id|.pwnterm-plugin> --task PWN-1
/plugin list
/plugin inspect <id> --task PWN-1
/plugin doctor <id> --task PWN-1
/plugin help
```

Arguments and flags (`--task`, `--dry-run`, `--no-store`, `--key`, `--pubkey`, `--sha256`, ...) are parsed strictly; unknown flags/extra args are rejected rather than silently ignored.

## Diagnosing Issues with `plugin doctor`

Whenever a plugin tool does not appear or refuses to launch, run `pwnterm plugin doctor <id> --task <task-ref>` (or `/plugin doctor <id>`). It checks every gate item by item (`✓` / `✗` / `○`) without echoing secret values and prints the **exact next command**:

1. package installed & manifest/file/archive digests match `plugin-lock.json`;
2. signature verified (for `stdio-mcp`, `http-mcp`, `c2-adapter`);
3. globally enabled;
4. plugin-side `TaskRestricted` lock and task authorization;
5. OS kernel sandbox backend (`sandbox-exec` / `bwrap`) operational (for `entrypoint.type=binary`);
6. required `permissions.secrets` (`env:VAR`) set (env or stored) and egress/network policy;
7. C2 endpoint/config/network readiness (URL policy, Sliver config structure, network allowlist).

Without `--task`, `doctor` reports `READY` / `NOT READY` and requires at least one task that authorizes the plugin; with `--task`, it reports `USABLE` / `NOT USABLE`.
