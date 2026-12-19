# PwnTerm — The Red-Team Agent for Your Terminal

> Remembers the engagement, locks your proxy and scope, and backs every finding with proof.

- Version: 2.1.1
- Platforms: macOS, Linux, Windows
- License and price: Free and open source under the MIT license. No account, no telemetry by default.
- Canonical: https://pwnterm.sh/

## Install

```sh
# macOS / Linux
curl -fsSL https://pwnterm.sh/install.sh | sh
# Windows (PowerShell)
irm https://pwnterm.sh/install.ps1 | iex
# Homebrew
brew tap expiol/tap && brew install pwnterm
# npm
npm install -g pwnterm
# Go
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

Then run `pwnterm`.

## Core capabilities

- **Attack memory**: Assets, credentials, and dead ends stay across compaction; resume anytime.
- **Auth comparison**: Compare admin, user, and unauthenticated responses in one step.
- **Live shells**: Keep interactive shells, SSH sessions, and callback listeners running.
- **Proxy kill-switch**: Block off-limits targets; if your proxy drops, direct traffic locks.
- **Real proof**: Every finding carries captured traffic and a ready-to-run repro command.
- **Multi-machine**: Opt in to `/remote` to coordinate local and remote boxes from one page.

## Compared with coding agents

| | Coding agents | PwnTerm |
|---|---|---|
| Memory | Source edits, lost on compaction | Persistent attack graph + crash resume |
| Sessions | One-shot subshells | Persistent PTY/tmux + callback listeners |
| Auth bugs | Ad-hoc curl loops | One-call multi-role replay matrix |
| Boundaries | Env vars, leaks on drop | Enforced RoE + fail-closed proxy |
| Proof | Git diffs & prose | Linked HTTP/output proof & verifiable zip |

## Models

DeepSeek, Claude, OpenAI, Gemini, Ollama, vLLM, OpenRouter, Groq, Mistral, Bedrock, Vertex, any OpenAI-compatible gateway.

## FAQ

### How is PwnTerm different from Claude Code, Codex, or Pi?

Coding agents revolve around file edits and lose discovered hosts or dead-end paths when context compacts. PwnTerm keeps assets, credentials, hypotheses, and HTTP proofs persisted locally across the entire engagement.

### Can't a coding agent just run nuclei, httpx, or curl in Bash?

Raw scanner output floods a coding agent's context window, and ad-hoc curl scripts miss subtle authorization diffs. PwnTerm distills subfinder, httpx, naabu, and nuclei output into structured assets (archiving raw dumps out of context) and replays requests across `admin`, `user`, and unauthenticated roles in one call.

### How does it prevent out-of-scope traffic or real-IP leaks?

Coding agents rely on per-command environment variables that subprocesses often bypass. PwnTerm routes tools through a socket-level egress gateway: out-of-scope hosts are blocked, and if a pinned SOCKS5/HTTP proxy drops, active sockets sever and direct egress locks immediately.

### Does it open ports, send telemetry, or lock into one vendor?

No. Nothing listens and nothing is sent by default. Connect any of 20+ model providers or local Ollama/vLLM endpoints — and if you work across jumpboxes or remote workers, opt in to `/remote` to orchestrate zero-key nodes from one workspace.

## Links

- [Docs (README)](https://github.com/expiol/pwnterm#readme)
- [GitHub repository](https://github.com/expiol/pwnterm)
- [Releases](https://github.com/expiol/pwnterm/releases)
- [Changelog](https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md)
- [Website (简体中文)](https://pwnterm.sh/zh/)
- [llms.txt](https://pwnterm.sh/llms.txt)

For authorized security testing only.
