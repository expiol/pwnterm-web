> Canonical HTML: https://pwnterm.sh/docs/install-and-first-task/ | Full index: https://pwnterm.sh/llms.txt

# Install & First Engagement

PwnTerm compiles to a single static Go binary (`CGO_ENABLED=0`) containing the terminal UI, pure-Go SQLite engine, Egress Scope Gateway, deterministic HTTP verification oracles, CDP browser controller, `/remote` web workspace, `hub`/`drone` fleet runtime, and a bundled first-party plugin catalog (real Caldera/Sliver C2 setup, read-only MCP, playbook/report packs). No Python, Node.js, or external database daemon is required.

## System Requirements

| Platform | Architectures | Optional Host Binaries |
| --- | --- | --- |
| **macOS** (`13+`) | `arm64` (Apple Silicon), `amd64` | Chrome / Chromium (for `browser` tool); `/usr/bin/sandbox-exec` is built into macOS for binary plugins |
| **Linux** | `amd64`, `arm64` | Chrome / Chromium (for `browser` tool); `bwrap` (`bubblewrap`) required if running third-party binary plugins; `tmux` optional for detachable PTY backend |
| **Windows** (`10/11`) | `amd64`, `arm64` | Chrome / Edge Chromium (for `browser` tool); Note: third-party `entrypoint.type=binary` plugins fail closed on Windows because no Seatbelt/bwrap kernel sandbox is available |

## Installation Methods

### 1. Verified Shell Installer (macOS & Linux — Recommended)

The POSIX installer detects your OS/CPU, downloads the release archive and `checksums.txt` over HTTPS, verifies the SHA-256 digest before extraction, and installs `pwnterm` into `~/.local/bin` (or `/usr/local/bin` when writable):

```bash title="macOS / Linux"
curl -fsSL https://pwnterm.sh/install.sh | sh
pwnterm version
```

### 2. Verified PowerShell Installer (Windows)

The PowerShell installer verifies the archive hash with `Get-FileHash -Algorithm SHA256` against `checksums.txt`, places `pwnterm.exe` under `%LOCALAPPDATA%\Programs\pwnterm\bin`, and adds it to your user `PATH`:

```powershell title="Windows PowerShell"
irm https://pwnterm.sh/install.ps1 | iex
pwnterm version
```

### 3. Homebrew, npm, or Go Toolchain

```bash title="Package Managers"
# Homebrew (macOS & Linux)
brew tap expiol/tap && brew install pwnterm

# npm global wrapper (downloads platform-matched verified binary)
npm install -g pwnterm

# Build from source (requires Go 1.26+)
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

### 4. Environment Health Check

Run `pwnterm doctor` anytime (or `/doctor` inside the TUI) to inspect configuration permissions, SQLite WAL state, catalog adapters, Chrome availability, and OS sandbox readiness:

```bash title="Diagnostic Check"
pwnterm doctor
```

## First-Run Onboarding: Proxy & Model Setup

Run `pwnterm` with no arguments to launch the interactive terminal UI:

```bash
pwnterm
```

When `~/.pwnterm/config.json` has no configured model profile yet, PwnTerm opens the guided setup screen:

1. **Optional Egress Proxy First (`⇄ Configure proxy`)**: If your workstation sits behind a corporate proxy, or if you want both model discovery (`/v1/models`) and tool traffic routed through a local SOCKS5/HTTP tunnel (`socks5://127.0.0.1:1080` or `http://127.0.0.1:8080`) from packet zero, select the proxy entry first. PwnTerm probes the upstream and pins the fail-closed dialer immediately.
2. **Choose Any Model Provider**: Pick from 20+ built-in providers (DeepSeek, Anthropic Claude, OpenAI, Google Gemini, OpenRouter, Groq, Mistral, xAI, Qwen, GLM, Kimi, Bedrock, Vertex, local Ollama, vLLM, LM Studio) or choose **Custom OpenAI-Compatible Gateway** to enter a base URL and auto-discover available models.
3. **Automatic Context Window Detection**: PwnTerm reads the model's native context window automatically (for example `1,048,576` tokens on 1M-context models or `128,000` / `200,000` tokens on standard models) without artificially clamping you to legacy limits.

> [!TIP]
> Prefer headless setup for CI or disposable VMs? Configure a profile directly from the CLI without echoing secrets into shell history by passing environment variables or `pwnterm config set`:
> `pwnterm config set --provider deepseek --model deepseek-chat --api-key "$DEEPSEEK_API_KEY"`

## Walkthrough: Your First Scoped Engagement

You do not need to memorize complex CLI flags to run an assessment. Start `pwnterm` and describe the authorized engagement in plain language.

### Step 1: Define Scope, Exclusions & Roles Naturally

Type a natural prompt in the TUI:

```text title="Interactive Prompt"
Assess https://api.staging.acme.test for cross-tenant authorization bugs.
Keep /api/v1/admin/purge strictly out of scope.
Use these two test accounts:
- tenant_a_owner: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6...
- tenant_b_member: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6...
Import https://api.staging.acme.test/openapi.json first and check invoice and API-key endpoints.
```

Behind the scenes, PwnTerm executes deterministic workspace mutations (prompting for operator confirmation where policy requires):

- Creates and binds task `PWN-1` with `include: ["api.staging.acme.test"]` and `exclude: ["api.staging.acme.test/api/v1/admin/purge"]`.
- Stores `tenant_a_owner` and `tenant_b_member` in the encrypted/0600-guarded `identities` table (redacting raw tokens from future summaries and export bundles).
- Calls `sync_recon` to parse `openapi.json`, seeding every documented `(method, path_template)` into the `assets` table and initializing the `Endpoint × Role` coverage matrix.

### Step 2: Multi-Role Replay & Oracle Verification

Instead of writing fragile `curl` loops, the agent:

1. Trigger-loads the `bughunt-bola` playbook via `Skill`.
2. Calls `traffic_replay_matrix` across `tenant_a_owner`, `tenant_b_member`, and `unauth` on `/api/v1/tenants/42/keys`.
3. Observes a `200 OK` cross-tenant read and logs a **Candidate** finding via `report_finding` (`verificationState = candidate`).
4. Calls `run_oracle(oracle="bola-diff", ...)` to prove the vulnerability deterministically. The Go oracle sends live scoped probes for `owner`, `attacker`, `unauth`, plus a randomized nonexistent-resource negative control (`/api/v1/tenants/nc-9f41c08a2b1e7d04/keys`) to rule out soft-200 catch-all responses.
5. Only when every assertion passes does the server write a `deterministic_rule` receipt (`oracle:bola-diff:v1`) and promote the finding from `candidate` to **`verified`**.

### Step 3: Inspect Findings, Export Proof & Reports

Check your verified results and generate deliverables directly from the TUI or CLI:

```bash title="Inspect & Export"
# Inside TUI:
/finding list
/board
/report markdown technical
/report zip

# Or from the terminal CLI:
pwnterm finding list --task PWN-1
pwnterm proof export --finding <finding-id> -o pwn1-bola.capsule.json
pwnterm report bundle --task PWN-1 -o pwn1-evidence.zip
pwnterm verify-bundle pwn1-evidence.zip
```

## Crash Recovery & Resuming Runs

Every completed model turn and tool result checkpoints safely into `platform.db` (`agent_runs` and `run_events`), including token usage and CNY/USD cost accumulators. If your terminal closes, SSH disconnects, or a proxy kill-switch halts execution:

```bash title="Resume Without Replaying Mutating Calls"
# Resume the most recent interrupted run
pwnterm resume --last

# Or list durable runs and pick a specific run ID
pwnterm runs --task PWN-1
pwnterm resume run_01j8...
```

`pwnterm resume` reconstructs exact state from the last committed safe point without double-executing mutating tool calls.

## Keeping PwnTerm Updated

In interactive TUI sessions, PwnTerm performs a silent, non-blocking 24-hour cached release check (skipped automatically when opted out or locked) and shows a subtle single-line hint when a newer release is available.

- Run `/update` inside the TUI (or `pwnterm update` in your shell) to check and upgrade.
- The updater routes through your active proxy policy (including task `DefaultProxyProfile`), downloads `checksums.txt`, verifies the binary's SHA-256 digest before staging, and prompts you to restart.
