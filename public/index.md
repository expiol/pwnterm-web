# PwnTerm — The Red-Team Agent for Your Terminal

> Remembers the engagement, locks your proxy and scope, and backs every finding with proof.

- Version: 3.7.0
- Platforms: macOS, Linux, Windows
- License: Free and open source (MIT). No account, no telemetry by default.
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
# npm / Go
npm install -g pwnterm
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

## Core capabilities

- **Attack memory**: SQLite v21 graph, credentials, FTS5 traffic, and dead ends survive compaction; resume anytime.
- **Progressive arsenal**: 15 resident tools scale on demand to 80 built-in primitives (`ToolSearch`), 40 CLI adapters (`tool_install`), and 5 bundled plugins (`plugin_install`) with live `[y/N]` approval.
- **7 live oracles & review**: Deterministic verification (`bola-diff`, `bfla-write`, `unauth-exposure`, `auth-boundary`, `oast-callback`, `boolean-diff`, `timing-diff`), adversarial `pwnterm review`, and token-free Proof Capsules.
- **Auth & zero-MITM Chrome**: Multi-role replay matrices, `identity_session` cookie sync, and controlled Chrome with automatic CDP HTTPS capture.
- **Scope & proxy kill-switch**: Versioned RoE, Target Gate, scope-drift alerts, `--readonly` / `--disallow-tools` boundaries, and named fail-closed proxy profiles.
- **Zero-key fleet & OS sandbox**: Coordinate SSH zero-port drones via `/remote` without leaking API keys, and run signed C2/MCP plugins inside Seatbelt or `bubblewrap`.

## Compared with coding agents

| Dimension | Coding agents | PwnTerm (`v3.7.0`) |
|---|---|---|
| Memory | Source edits, lost on compaction | SQLite v21 attack graph + FTS5 traffic + resume |
| Tools | Static prompt bloat or raw Bash | 15 resident → 80 built-ins + live-approved `tool_install` |
| Sessions | One-shot subshells | Persistent PTY/tmux + zero-MITM CDP Chrome |
| Auth & race | Ad-hoc curl loops | Multi-role matrix, ID flow, HTTP/2 race & 11 playbooks |
| Boundaries | Env vars, leaks on drop | Target Gate, scope-drift guard, proxy kill-switch, `--readonly` |
| Proof | Git diffs & prose | 7 live oracles, `pwnterm review` & Proof Capsules |

## Models

DeepSeek, Claude, OpenAI, Gemini, Ollama, vLLM, OpenRouter, Groq, Mistral, Bedrock, Vertex, or any OpenAI-compatible gateway.

## FAQ

### How is PwnTerm different from Claude Code, Codex, or Pi?

Coding agents revolve around file edits and lose discovered hosts or dead-end paths when context compacts. PwnTerm keeps assets, credentials, hypotheses, negative controls, and HTTP proofs persisted locally across the entire engagement.

### Can't a coding agent just run nuclei, httpx, or curl in Bash?

Raw scanner output floods a coding agent's context window, and ad-hoc curl scripts miss subtle auth or race bugs. PwnTerm distills scanner output into SQLite, replays multi-role matrices, loads 80 native primitives on demand (HTTP/2 race, OAST, mutators, SAST-to-DAST), and proposes missing CLI tools via live `[y/N]` approval.

### How does it prevent out-of-scope traffic or real-IP leaks?

PwnTerm routes tools and sandboxed plugins through a socket-level egress gateway: out-of-scope hosts are blocked, scope drift triggers alerts, and if a pinned SOCKS5/HTTP proxy drops, active sockets sever and direct egress locks immediately.

### Does it open ports, send telemetry, or lock into one vendor?

No. Nothing listens and nothing is sent by default. Connect any of 20+ model providers or local Ollama/vLLM endpoints — and opt in to `/remote` only when orchestrating zero-key remote nodes.

## Links

- [Technical Documentation](https://pwnterm.sh/docs/) ([Markdown](https://pwnterm.sh/docs/index.md))
- [GitHub repository](https://github.com/expiol/pwnterm) · [Releases](https://github.com/expiol/pwnterm/releases) · [Changelog](https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md)
- [Website (简体中文)](https://pwnterm.sh/zh/) · [llms.txt](https://pwnterm.sh/llms.txt)

For authorized security testing only.
