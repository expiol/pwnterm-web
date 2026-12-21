> Canonical HTML: https://pwnterm.sh/docs/everyday-use/ | Full index: https://pwnterm.sh/llms.txt

# Everyday Use: CLI, Slash Palette, Tasks & Upgrades

PwnTerm is designed so you can drive 95% of an engagement conversationally inside the TUI while keeping deterministic CLI subcommands available for scripting, CI pipelines, and air-gapped verification.

## Conversational Configuration (`pwnterm-settings`)

Except for initial LLM API key onboarding, almost every runtime setting can be inspected and adjusted by simply asking the agent in natural language. When you ask to change proxy, scope, budget, or fleet settings, PwnTerm loads its built-in `pwnterm-settings` skill and calls `configure_engagement` or `configure_runtime` (with interactive operator approval for security-sensitive mutations):

- *"Pin tool traffic to `socks5://127.0.0.1:7890`, verify connectivity first, and leave model API traffic direct."*
- *"Add `sso.acme.test` to scope, exclude `/logout` and `/admin/reset`, and cap this task at ¥35 CNY."*
- *"Switch report template to `technical` and enable Target Gate for wildcard subdomains."*
- *"Enroll `ubuntu@10.0.4.12` over SSH as node `dmz-jump` and route `10.24.0.0/16` checks through it."*

> [!NOTE]
> Security boundaries remain operator-governed even under `--yes` or `bypassPermissions`: the model **cannot** silently widen `allowedProxyProfiles`, **cannot** silently install/enable/grant plugins (`allowedPlugins`), and **cannot** bypass per-call C2 execution tickets. For plugins, the model may read-only search the catalog (`plugin_search`) and **propose** a bundled install (`plugin_install`), but every install shows a live approval card and proceeds only on an operator `y`; `--yes`/bypass/non-interactive runs cannot bypass it, and the model never supplies secrets.

## Interactive TUI Controls & Slash Palette

Type `/` on an empty line in the TUI to open the interactive fuzzy-filtered command palette with `Tab` completion:

| Slash Command | Common Subcommands | What It Controls |
| --- | --- | --- |
| `/model` | `<provider>`, `--proxy <url>`, `--proxy-llm` | Open interactive model/provider picker or switch active model & session proxy inline. |
| `/profile` | `<saved-profile-name>` | Switch between saved provider profiles in `config.json` (for example `deepseek-fast` vs `claude-audit`). |
| `/mode` | `attack`, `recon`, `audit`, `analysis`, `report` | Switch workflow posture and refresh resident tool footprint (shorthand: `/recon <prompt>`). |
| `/prompt` | `auto`, `aggressive`, `relaxed`, `guarded` | Inspect or override the system prompt framing template. |
| `/task` | `list`, `show <id>`, `use <id>`, `create`, `scope` | Manage `PWN-1..N` engagement tasks and authorized target scopes. |
| `/roe` | `show`, `history`, `explain <url>`, `stop`, `resume` | Inspect active Rules of Engagement + SHA-256 hash, test why a URL is allowed/blocked, or trigger emergency stop. |
| `/targets` | `list`, `approve <host>`, `deny <host>` | Review and approve/deny newly discovered hosts held by the wildcard Target Gate. |
| `/proxy` | `status`, `custom`, `reconnect`, `llm`, `save`, `clear`, `profiles`, `profile reconnect <id>`, `task [show\|set\|clear]` | Manage the global fail-closed proxy kill-switch and v3.2 named per-task Proxy Profiles. |
| `/plugin` | `list`, `catalog`, `add <id>`, `setup c2-caldera\|c2-sliver`, `secret set\|clear\|list`, `use <id>`, `inspect <id>`, `doctor <id>`, `help` | Browse real bundled integrations, configure real C2 + the 0600 secret store, enable/authorize task plugins, and diagnose readiness. |
| `/finding` | `list` | List verified findings vs unverified candidates for the active task. |
| `/report` | `markdown`, `html`, `zip`, `executive`, `technical` | Export engagement reports or SHA-256-manifested evidence ZIP bundles. |
| `/remote` | `local` | Start (if needed) and open the local authenticated Web Workspace (`127.0.0.1`) in your browser. |
| `/context` | `set <tokens\|auto>`, `reserve <tokens>`, `keep <tokens>` | View live token window utilization or tune compaction thresholds (e.g., `/context set 300k`). |
| `/compact` | *(none)* | Flush durable facts to SQLite and compact conversation history immediately with state rehydration. |
| `/permissions` | `default`, `plan`, `bypass` | Adjust tool confirmation mode (`bypass` requires explicit double confirmation and still enforces hard gates). |
| `/jobs` (`/bg`) | `list`, `kill <id>` | Inspect or terminate background tasks and sub-agent runs. |
| `/runs` / `/resume` | `last`, `<run-id>` | List durable checkpointed runs or resume the latest interrupted execution. |
| `/board` (`/egress`) | *(none)* | Display live workspace asset/finding counters and egress gateway telemetry. |
| `/why` / `/timeline` | *(optional limit)* | Explain recent policy/scheduler decisions or inspect the chronological activity timeline. |
| `/update` | *(none)* | Force a fresh release check and run the confirm-first, proxy-aware SHA-256 self-updater. |

### Terminal Ergonomics

- **Drag-to-Select Copy & `/copy`**: Highlighting text in the terminal copies cleanly without TUI border garbage, or use `/copy` to copy the latest response / command block to the system clipboard.
- **Clickable Links & `/open`**: URLs and local report paths render with OSC-8 terminal hyperlinks where supported and can be opened via `/open`.
- **Live Streaming & Approval Cards**: Streaming reasoning, tool execution durations, diff tables, and `[y]es / [N]o / [a]lways for this session` permission prompts render inline in real time. Pressing `a` remembers the normalized tool/command class for the remainder of the session so repetitive recon tools do not re-prompt every turn.

## Managing Engagement Tasks (`PWN-1..N`)

Every assessment artifact in PwnTerm belongs to a task (`PWN-1`, `PWN-2`, ...). Keeping engagements separated by task ensures credentials, traffic logs, findings, proxy profiles, and allowed plugins never bleed across clients.

```bash title="Task Lifecycle via CLI"
# Create a scoped task
pwnterm task create "Acme Q4 API Assessment" \
  --scope "api.acme.test,*.staging.acme.test,!api.acme.test/v1/admin/destroy"

# Inspect tasks and active scope
pwnterm task list
pwnterm task show PWN-1

# Bind an interactive TUI session directly to PWN-1
pwnterm --task PWN-1
```

### Native CNY & USD Task Cost Budgets

Long autonomous assessments or multi-branch sub-agent runs can be capped with hard currency budgets enforced **before** each model request:

- **Native CNY Pricing (`maxCostCny`)**: For providers priced in RMB (such as DeepSeek peak/off-peak schedules), PwnTerm computes exact time-aware CNY cost per response without lossy FX estimation and displays native `¥` totals in the TUI footer.
- **USD Compatibility (`maxCostUsd`)**: Available for USD-billed providers (Anthropic, OpenAI, OpenRouter, Gemini) and mixed fallback chains.
- Set via natural language (`configure_engagement(max_cost_cny=50)` / `max_cost_usd=10`), and PwnTerm persists accumulated cost inside safe-point checkpoints across `pwnterm resume`.

## Context Budgeting & Lossless Compaction

PwnTerm uses **token-native context budgeting** derived automatically from your active model's metadata:

- Automatic compaction triggers when prompt usage reaches `ContextWindow - ContextReserveTokens`.
- You can inspect current token breakdown with `/context`, override the window (`/context set 256k`), or reset to model metadata (`/context auto`).
- Unlike chat-only CLIs where compaction discards earlier discoveries, `/compact` reads live rows from `platform.db` (`tasks`, `assets`, `identities`, `hypotheses`, `findings`, `security_controls`, `sessions`) and injects a structured **Engagement Rehydration Block** at the head of the compacted window.

## Headless One-Shot & CI Automation (`-p --json`)

Use `-p` (`--print`) and `--json` to run PwnTerm inside scripts, scheduled jobs, or evaluation harnesses:

```bash title="Headless JSON Event Stream"
pwnterm -p "Verify whether CVE-2024-XXXX reproduction still succeeds on https://staging.acme.test" \
  --task PWN-1 \
  --roe ./roe-staging.yaml \
  --proxy socks5://127.0.0.1:1080 \
  --max-turns 25 \
  --json > run-events.jsonl
```

When `-p`, `--json`, or non-TTY stdout is active, startup update hints are completely suppressed so stdout remains pure machine-parseable JSON.

## Workspace Maintenance (`backup`, `prune`, `doctor`)

```bash title="Database Hygiene"
# Create an atomic, owner-only (0600) SQLite backup snapshot
pwnterm backup --output ~/backups/pwnterm-2026-12.db

# Dry-run pruning of terminal tasks (done/failed/stopped) older than 30 days
pwnterm prune --older-than 720h

# Execute deletion after reviewing the dry-run summary
pwnterm prune --older-than 720h --yes
```
