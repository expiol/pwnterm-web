> Canonical HTML: https://pwnterm.sh/docs/install-and-first-task/ | Full index: https://pwnterm.sh/llms.txt

# Install & First Engagement

PwnTerm ships as a single static Go binary (`CGO_ENABLED=0`) bundling the TUI, pure-Go SQLite engine, Egress Scope Gateway, 80 built-in agent tools, 7 live verification oracles, CDP browser controller, `/remote` Web Workspace, `hub`/`drone` fleet runtime, 40 CLI adapter guides, and 5 first-party plugins.

## System Requirements

| Platform | Architectures | Optional Host Binaries |
| --- | --- | --- |
| **macOS** (`13+`) | `arm64`, `amd64` | Chrome / Chromium (`browser` tool); `/usr/bin/sandbox-exec` is built in for binary plugins |
| **Linux** | `amd64`, `arm64` | Chrome / Chromium; `bwrap` (`bubblewrap`) for binary plugins / script mutators; `tmux` optional |
| **Windows** (`10/11`) | `amd64`, `arm64` | Chrome / Edge Chromium (`entrypoint.type=binary` plugins fail closed without kernel sandbox) |

## Installation

```bash title="macOS / Linux (SHA-256 Verified)"
curl -fsSL https://pwnterm.sh/install.sh | sh
pwnterm version
```

```powershell title="Windows PowerShell (SHA-256 Verified)"
irm https://pwnterm.sh/install.ps1 | iex
pwnterm version
```

```bash title="Homebrew / npm / Go (1.26+)"
brew tap expiol/tap && brew install pwnterm
npm install -g pwnterm
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

Run `pwnterm doctor` anytime (or `/doctor` in the TUI) to check permissions, SQLite WAL state, `PATH` tool adapters, Chrome, and OS sandbox readiness.

## First-Run Onboarding

Launch `pwnterm` with no arguments:

1. **Optional Egress Proxy First (`⇄ Configure proxy`)**: Pin `socks5://127.0.0.1:1080` or `http://127.0.0.1:8080` before model discovery so every packet routes fail-closed from turn zero.
2. **Any Model Provider**: Pick from 20+ providers (DeepSeek, Claude, OpenAI, Gemini, OpenRouter, Groq, Mistral, Qwen, GLM, Kimi, Bedrock, Vertex, Ollama, vLLM) or any custom OpenAI-compatible URL; context windows auto-detect from model metadata.
3. **Headless Setup**: Configure non-interactively via `pwnterm config set --provider deepseek --model deepseek-chat --api-key "$DEEPSEEK_API_KEY"`.

## Walkthrough: First Scoped Engagement

### 1. Describe Scope, Roles & Specs in Plain Language

```text title="Interactive TUI Prompt"
Assess https://api.staging.acme.test for cross-tenant authorization bugs.
Exclude /api/v1/admin/purge.
Use roles:
- tenant_a_owner: Bearer eyJhbGciOi...
- tenant_b_member: Bearer eyJhbGciOi...
Import https://api.staging.acme.test/openapi.json and audit invoice and API-key routes.
```

PwnTerm creates task `PWN-1`, binds `include`/`exclude` rules, stores redacted tokens in `identities`, and runs `sync_recon` to seed OpenAPI routes and the `Endpoint × Role` matrix.

### 2. Multi-Role Replay & Live Oracle Proof

1. Loads `bughunt-bola` via `Skill` and `traffic_replay_matrix` / `run_oracle` via `ToolSearch`.
2. Replays `tenant_a_owner`, `tenant_b_member`, and `unauth` on `/api/v1/tenants/42/keys` in one call.
3. Logs an unverified `candidate` via `report_finding`, then executes `run_oracle(oracle="bola-diff", ...)` with a live random `nc-<16hex>` negative control to rule out soft-200 SPA fallbacks before promoting the finding to **`verified`**.

### 3. Review, Export Proof & Deliverables

```bash title="CLI Review & Deliverables"
pwnterm review --task PWN-1
pwnterm finding list --task PWN-1
pwnterm proof export --finding <finding-id> -o pwn1-bola.capsule.json
pwnterm report generate --task PWN-1 --template technical -o report.md
pwnterm report bundle --task PWN-1 -o pwn1-evidence.zip
pwnterm verify-bundle pwn1-evidence.zip
```

## Crash Recovery & Self-Update

Every turn checkpoints token usage, CNY/USD cost, and state into `platform.db`:

```bash title="Resume & Upgrade"
pwnterm resume --last          # Resume without replaying mutating tool calls
pwnterm runs --task PWN-1      # Inspect durable run checkpoints
pwnterm update                 # Or /update in TUI: proxy-aware SHA-256 self-upgrade
```
