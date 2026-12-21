# PwnTerm — The Red-Team Agent for Your Terminal

> Remembers the engagement, locks your proxy and scope, and backs every finding with proof.

- Version: 3.5.1
- Platforms: macOS, Linux, Windows
- License and price: Free and open source under the MIT license. No account, no telemetry by default.
- Canonical: https://pwnterm.sh/
- Technical Documentation: https://pwnterm.sh/docs/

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
- **Auth & browser**: Compare multi-role API responses in one step and drive controlled Chrome sessions.
- **Oracle-verified proof**: Live deterministic oracles verify findings and seal replayable Proof Capsules.
- **Proxy kill-switch**: Named proxy profiles block off-limits targets and lock direct traffic on drop.
- **Sandboxed plugins**: Real C2 (Caldera/Sliver), read-only MCP, and playbooks with operator-approved installs, a 0600 secret store, and Seatbelt / bubblewrap sandboxes.
- **Zero-key fleet**: Opt in to `/remote` to coordinate local and remote boxes without leaking keys.

## Compared with coding agents

| | Coding agents | PwnTerm |
|---|---|---|
| Memory | Source edits, lost on compaction | Persistent attack graph + crash resume |
| Sessions | One-shot subshells | Persistent PTY/tmux + controlled Chrome |
| Auth bugs | Ad-hoc curl loops | Multi-role matrix + 11 tactical playbooks |
| Boundaries | Env vars, leaks on drop | Target Gate + named proxy kill-switch |
| Proof | Git diffs & prose | Live verification oracles & Proof Capsules |
| Plugins | Unrestricted host scripts | Ed25519-signed bundles + OS kernel sandbox |

## Models

DeepSeek, Claude, OpenAI, Gemini, Ollama, vLLM, OpenRouter, Groq, Mistral, Bedrock, Vertex, any OpenAI-compatible gateway.

## FAQ

### How is PwnTerm different from Claude Code, Codex, or Pi?

Coding agents revolve around file edits and lose discovered hosts or dead-end paths when context compacts. PwnTerm keeps assets, credentials, hypotheses, negative controls, and HTTP proofs persisted locally across the entire engagement.

### Can't a coding agent just run nuclei, httpx, or curl in Bash?

Raw scanner output floods a coding agent's context window, and ad-hoc curl scripts miss subtle authorization diffs. PwnTerm distills subfinder, httpx, naabu, and nuclei output into structured assets (archiving raw dumps out of context), replays requests across `admin`, `user`, and unauthenticated roles in one call, and verifies candidates with live deterministic oracles.

### How does it prevent out-of-scope traffic or real-IP leaks?

Coding agents rely on per-command environment variables that subprocesses often bypass. PwnTerm routes tools and sandboxed plugins through a socket-level egress gateway: out-of-scope hosts are blocked, and if a pinned SOCKS5/HTTP proxy drops, active sockets sever and direct egress locks immediately.

### Does it open ports, send telemetry, or lock into one vendor?

No. Nothing listens and nothing is sent by default. Connect any of 20+ model providers or local Ollama/vLLM endpoints — and if you work across jumpboxes or remote workers, opt in to `/remote` to orchestrate zero-key nodes from one workspace.

## Links

- [Technical Documentation](https://pwnterm.sh/docs/) ([Markdown](https://pwnterm.sh/docs/index.md))
- [GitHub repository](https://github.com/expiol/pwnterm)
- [Releases](https://github.com/expiol/pwnterm/releases)
- [Changelog](https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md)
- [Website (简体中文)](https://pwnterm.sh/zh/)
- [llms.txt](https://pwnterm.sh/llms.txt)

For authorized security testing only.
