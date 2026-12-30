#!/usr/bin/env python3
"""Static multi-page bilingual documentation builder for pwnterm.sh/docs/.

Reads Markdown chapters from docs-src/en/<slug>.md and docs-src/zh/<slug>.md
and generates:
  - public/docs/[<slug>/]index.html & index.md
  - public/zh/docs/[<slug>/]index.html & index.md
  - public/llms.txt
  - public/.well-known/ai-catalog.json
  - public/sitemap.xml
  - public/_headers
"""

from __future__ import annotations

import html
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS_SRC = ROOT / "docs-src"
PUBLIC = ROOT / "public"
VERSION = "3.9.2"
LASTMOD = "2026-12-29"


@dataclass(frozen=True)
class DocPage:
    slug: str  # "index" for /docs/, otherwise folder slug e.g. "architecture"
    group_en: str
    group_zh: str
    title_en: str
    title_zh: str
    short_en: str
    short_zh: str
    desc_en: str
    desc_zh: str

    def url_path(self, lang: str) -> str:
        prefix = "/docs/" if lang == "en" else "/zh/docs/"
        return prefix if self.slug == "index" else f"{prefix}{self.slug}/"

    def md_path(self, lang: str) -> str:
        return f"{self.url_path(lang)}index.md"

    def out_dir(self, lang: str) -> Path:
        base = PUBLIC / ("docs" if lang == "en" else "zh/docs")
        return base if self.slug == "index" else (base / self.slug)


PAGES: list[DocPage] = [
    # Group 1: Start Here
    DocPage(
        slug="index",
        group_en="Start Here",
        group_zh="快速开始",
        title_en="What is PwnTerm?",
        title_zh="什么是 PwnTerm？",
        short_en="Overview",
        short_zh="总览与核心概念",
        desc_en="PwnTerm v3.9.2 overview: hybrid SQLite v22 + JSONL/asciinema attack memory, 4-zone attack topology & evidence graph UI, 83 on-demand tools, 15 playbooks + default OPSEC tradecraft, 7 live oracles, and scope/proxy kill-switches.",
        desc_zh="PwnTerm v3.9.2 文档总览：SQLite v22 + JSONL/asciinema 混合攻防记忆、4 分区攻击拓扑与证据链 UI、83 个按需内置工具、15 套战术 Playbook + 默认 OPSEC 实战规范、7 类在线验证器与范围代理熔断。",
    ),
    DocPage(
        slug="install-and-first-task",
        group_en="Start Here",
        group_zh="快速开始",
        title_en="Install & First Engagement",
        title_zh="安装与第一场评估任务",
        short_en="Install & First Engagement",
        short_zh="安装与首次实战",
        desc_en="Install PwnTerm v3.9.2 on macOS, Linux, or Windows, configure your model provider and proxy, run your first scoped assessment, and verify findings with live oracles.",
        desc_zh="在 macOS、Linux 或 Windows 安装 PwnTerm v3.9.2，完成模型与代理引导，跑通第一场带范围控制与在线真值验证的授权安全评估。",
    ),
    DocPage(
        slug="how-it-works",
        group_en="Start Here",
        group_zh="快速开始",
        title_en="How It Works: Loop & Progressive Capability",
        title_zh="工作原理：四阶段闭环与三层渐进能力",
        short_en="How It Works",
        short_zh="工作原理与渐进挂载",
        desc_en="PwnTerm's 4-phase assessment loop, prompt postures, workflow modes, and 3-layer progressive capability growth (ToolSearch primitives, tool_install CLI adapters, and plugin_install).",
        desc_zh="解析定界路由、探测蒸馏、真值核验、交付重放四阶段引擎，以及内置原语 ToolSearch、40 个 CLI 适配器 tool_install 与 5 个内置插件 plugin_install 三层渐进扩展。",
    ),
    DocPage(
        slug="everyday-use",
        group_en="Start Here",
        group_zh="快速开始",
        title_en="Everyday Use: CLI, Slash Commands & Tasks",
        title_zh="日常使用：CLI、斜杠命令与任务管理",
        short_en="Everyday Use & Tasks",
        short_zh="日常使用与任务管理",
        desc_en="Interactive TUI slash commands, PWN-N tasks, CNY/USD cost caps, compaction, pwnterm review finding checks, --readonly / --disallow-tools boundaries, and SHA-256 updates.",
        desc_zh="掌握交互终端斜杠命令、PWN-N 任务与 CNY/USD 预算、无损上下文压缩、pwnterm review 确定性质疑审查、--readonly 物理只读边界与安全自升级。",
    ),
    DocPage(
        slug="scenarios",
        group_en="Start Here",
        group_zh="快速开始",
        title_en="Real-World Security Assessment Scenarios",
        title_zh="真实红队与安全评估场景实战",
        short_en="Real-World Scenarios",
        short_zh="五大真实实战场景",
        desc_en="End-to-end playbooks for multi-tenant BOLA/race audits, SSO/MFA SPA testing with zero-MITM Chrome capture, multi-proxy pinning, zero-key pivoting, and Proof Capsule CI replay.",
        desc_zh="五个端到端实战剧本：多租户越权与竞态审计、SSO/MFA 前端免证书 CDP 抓包评估、多代理锁死路由、免密钥内网跳板穿透与修复后证据胶囊回归。",
    ),
    # Group 2: Core Architecture
    DocPage(
        slug="architecture",
        group_en="Core Architecture",
        group_zh="核心架构",
        title_en="System Architecture & SQLite World Graph (v21)",
        title_zh="系统架构与 SQLite 攻防世界图（Schema v21）",
        short_en="World Graph & Compaction",
        short_zh="攻防世界图与压缩",
        desc_en="Single-binary Go architecture, platform.db SQLite Schema v21 (FTS5 trigram traffic_fts, CAS spill, OAST, mutators, race runs, ID flow), scanner distillers, and compaction rehydration.",
        desc_zh="拆解单二进制 Go 架构、platform.db SQLite Schema v21（FTS5 trigram 全文流量检索、CAS 归档、OAST、变异器与对象流图）、扫描蒸馏器与压缩状态回注。",
    ),
    DocPage(
        slug="egress-and-proxies",
        group_en="Core Architecture",
        group_zh="核心架构",
        title_en="Rules of Engagement, Target Gate & Proxy Profiles",
        title_zh="授权规则 RoE、目标门禁与命名代理路由",
        short_en="RoE, Target Gate & Proxies",
        short_zh="RoE、目标门禁与多代理",
        desc_en="Socket-level network boundaries: versioned RoE contracts, wildcard Target Gate approvals, sliding-window scope-drift detection, global proxy kill-switches, and named ProxyProfiles.",
        desc_zh="套接字层网络边界控制：带版本哈希的 RoE 合约、通配符 Target Gate 门禁、滑动窗口范围漂移检测、全局代理熔断与任务级命名代理路由。",
    ),
    DocPage(
        slug="verification-and-proof",
        group_en="Core Architecture",
        group_zh="核心架构",
        title_en="Server Truth, 7 Live Oracles, Review & Proof Capsules",
        title_zh="服务端真值、7 类在线验证器、审查与证据胶囊",
        short_en="7 Oracles, Review & Proof",
        short_zh="真值验证、审查与胶囊",
        desc_en="Candidate vs verified authority, 7 deterministic live oracles (bola-diff, bfla-write, unauth-exposure, auth-boundary, oast-callback, boolean-diff, timing-diff), pwnterm review, and mutator-aware Proof Capsules.",
        desc_zh="详解候选与已验证权威分级、7 类内置确定性在线验证器、pwnterm review 离线对抗性质疑审查，以及支持签名变异器重放的免凭证 Proof Capsule v1。",
    ),
    DocPage(
        slug="playbooks-and-coverage",
        group_en="Core Architecture",
        group_zh="核心架构",
        title_en="15 Bug-Hunt Playbooks, Default OPSEC Tradecraft & Coverage",
        title_zh="15 套漏洞挖掘 Playbook、默认 OPSEC 实战规范与覆盖率",
        short_en="Playbooks & Tradecraft",
        short_zh="战术 Playbook 与实战规范",
        desc_en="Two-layer default OPSEC tradecraft (pwnterm-tradecraft + task red-lines), 15 trigger-loaded MIT vulnerability playbooks, OpenAPI/GraphQL/gRPC/code route diffing, and Endpoint×Role coverage.",
        desc_zh="详解双层默认 OPSEC 实战规范（任务态红线 + pwnterm-tradecraft）、15 套按需挂载的内置漏洞狩猎 Playbook、前后端路由对账与接口×角色覆盖率矩阵。",
    ),
    # Group 3: Workbenches & Fleet
    DocPage(
        slug="browser-workbench",
        group_en="Workbenches & Fleet",
        group_zh="工作台与多机集群",
        title_en="Controlled Browser Workbench & Zero-MITM Capture",
        title_zh="受控 Chrome 工作台与免证书 HTTPS 流量采集",
        short_en="Controlled Browser",
        short_zh="受控浏览器工作台",
        desc_en="Scope-routed Go CDP Chrome workbench with zero-MITM HTTPS traffic ingestion into platform.db, RFC-6265 identity_session cookie sync, persistent profiles, screencasts, and Web takeover.",
        desc_zh="内置受控 Chrome 工作台指南：免装 CA 证书自动采集 HTTPS 报文入库、RFC-6265 会话 Cookie 同步、持久化配置、本地录屏与 Web 实时人工接管。",
    ),
    DocPage(
        slug="remote-and-fleet",
        group_en="Workbenches & Fleet",
        group_zh="工作台与多机集群",
        title_en="Web Workspace (/remote) & Zero-Key Distributed Fleet",
        title_zh="Web 工作台 (/remote) 与免密钥分布式集群",
        short_en="/remote, Hub & Drones",
        short_zh="/remote、Hub 与多机跳板",
        desc_en="Operate across laptops, VPS boxes, and internal SSH jumpboxes with zero API keys on edge nodes: /remote security, pwnterm hub, SSH zero-port drones, TLS pinning, and node+via pivoting.",
        desc_zh="零模型密钥下放的多机红队协同架构：本地 /remote 安全引导、自托管 pwnterm hub、SSH 零端口与 TLS 指纹锁定 drone 节点、node+via 二跳穿透与双端审计。",
    ),
    DocPage(
        slug="orchestration-and-subagents",
        group_en="Workbenches & Fleet",
        group_zh="工作台与多机集群",
        title_en="Hypothesis DAG Scheduler, Sub-Agents & Worker Traces",
        title_zh="假设依赖图调度、子 Agent 与工作轨迹共享",
        short_en="Hypothesis DAG & Sub-Agents",
        short_zh="假设调度与子 Agent",
        desc_en="Parallel exploration via acyclic hypothesis DAGs with VerifyFactProvenance gates, non-blocking L3 approvals, live steering, isolated sub-agents, and scrubbed worker trace search.",
        desc_zh="多分支并行评估编排：无环假设依赖图（DAG）与事实溯源门禁、非阻塞 L3 分支审批、实时 Steer 纠偏、上下文隔离子 Agent 与脱敏轨迹检索。",
    ),
    # Group 4: Plugin Platform & Sandboxing
    DocPage(
        slug="plugins-overview",
        group_en="Plugins & OS Sandbox",
        group_zh="插件平台与系统沙箱",
        title_en="Plugin Platform Architecture & Bundled Setup",
        title_zh="插件平台安全架构与内置插件配置",
        short_en="Plugin Overview & Setup",
        short_zh="插件架构与配置",
        desc_en="Operator-approved plugin platform: 5 bundled first-party integrations (Caldera, Sliver, CVE MCP, playbook, report), 0600 secret store, plugin_search, live-approved plugin_install, and doctor checks.",
        desc_zh="操作员审批式四层插件门禁：5 个内置第一方集成（Caldera、Sliver、CVE MCP、战术与报告包）、0600 密钥仓、plugin_search 与实时审批 plugin_install 及 doctor 诊断。",
    ),
    DocPage(
        slug="plugins-authoring",
        group_en="Plugins & OS Sandbox",
        group_zh="插件平台与系统沙箱",
        title_en="Authoring, Signing & Packing Custom Plugins",
        title_zh="开发、签名与打包自定义插件",
        short_en="Authoring, MCP & C2",
        short_zh="开发插件、MCP 与 C2 协议",
        desc_en="Developer specification for pwnterm-plugin.json v1, Playbook & Report packs, read-only Stdio/HTTP MCP adapters, the pwnterm-c2/1 JSON-RPC protocol, and Ed25519 .pwnterm-plugin bundles.",
        desc_zh="插件开发规范：pwnterm-plugin.json v1 清单、战术与报告内容包、只读 MCP 适配器、pwnterm-c2/1 JSON-RPC 协议以及 Ed25519 .pwnterm-plugin 签名打包流程。",
    ),
    DocPage(
        slug="os-sandbox",
        group_en="Plugins & OS Sandbox",
        group_zh="插件平台与系统沙箱",
        title_en="OS Kernel Sandbox: macOS Seatbelt & Linux bubblewrap",
        title_zh="OS 内核级沙箱：macOS Seatbelt 与 Linux bubblewrap",
        short_en="OS Kernel Sandbox",
        short_zh="Seatbelt 与 bwrap 沙箱",
        desc_en="Mandatory default-deny kernel sandboxing for binary plugins (and sandbox_js / sandbox_python mutators): generated Seatbelt SBPL profiles, Linux bubblewrap namespaces, and fail-closed rules.",
        desc_zh="第三方二进制插件与脚本变异器的强制内核沙箱机制：macOS Seatbelt SBPL 策略、Linux bubblewrap 命名空间隔离、子进程拦截与失败关闭边界。",
    ),
    # Group 5: Security, Eval & Reference
    DocPage(
        slug="security-and-eval",
        group_en="Security & Reference",
        group_zh="安全加固与参考附录",
        title_en="Host Hardening, Prompt-Injection Defense & Benchmarks",
        title_zh="宿主机加固、防提示注入与基准评测",
        short_en="Security & Eval",
        short_zh="安全加固与评测体系",
        desc_en="Host defense against hostile targets: ANSI stripping, taint fencing, ~/.pwnterm permission guards, physical --readonly / --disallow-tools gates, and Kestrel + TSecBench v2 evaluation.",
        desc_zh="面对恶意目标的宿主机自保与量化评测：终端转义剥离、污点隔离、~/.pwnterm 硬拦截、--readonly / --disallow-tools 物理边界，以及 Kestrel 与 TSecBench v2 评测。",
    ),
    DocPage(
        slug="reference-paths-and-config",
        group_en="Security & Reference",
        group_zh="安全加固与参考附录",
        title_en="Appendix A: File Paths, config.json, RoE & Environment",
        title_zh="附录 A：目录路径、config.json、RoE 与环境变量",
        short_en="Appendix A: Paths & Config",
        short_zh="附录 A：路径与配置规范",
        desc_en="Canonical reference for ~/.pwnterm layout and 0600 file modes, config.json v2 fields, ProxyProfiles schema, Rules of Engagement YAML/JSON contract, and PWNTERM_* environment variables.",
        desc_zh="PwnTerm 路径与配置速查字典：~/.pwnterm 目录权限、config.json v2 字段、命名代理配置规范、RoE YAML/JSON 合约与 PWNTERM_* 环境变量。",
    ),
    DocPage(
        slug="reference-commands-and-tools",
        group_en="Security & Reference",
        group_zh="安全加固与参考附录",
        title_en="Appendix B: CLI Subcommands, Slash Commands & 83 Agent Tools",
        title_zh="附录 B：CLI 子命令、斜杠面板与 83 个内置工具速查表",
        short_en="Appendix B: CLI & 83 Tools",
        short_zh="附录 B：命令与 83 个工具",
        desc_en="Complete cheat sheet for root CLI flags (--readonly, --disallow-tools), all 26 pwnterm subcommands (incl. review & gate), TUI slash commands, all 83 built-in tools, 40 CLI adapters, and v3.9.2 milestones.",
        desc_zh="一站式速查表：根 CLI 参数（含 --readonly、--disallow-tools）、26 个子命令（含 review 与 gate）、斜杠命令、83 个内置工具、40 个 CLI 适配器与 v3.9.2 版本演进。",
    ),
]


ALERT_LABELS = {
    "en": {
        "NOTE": "Note",
        "TIP": "Tip",
        "IMPORTANT": "Important",
        "WARNING": "Warning",
        "CAUTION": "Caution",
    },
    "zh": {
        "NOTE": "说明",
        "TIP": "提示",
        "IMPORTANT": "重要",
        "WARNING": "注意",
        "CAUTION": "警告",
    },
}


def slugify(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    clean = re.sub(r"`([^`]+)`", r"\1", clean)
    s = re.sub(r"[^a-zA-Z0-9\u4e00-\u9fff]+", "-", clean.strip().lower()).strip("-")
    return s or "section"


def render_inline(text: str) -> str:
    """Render inline Markdown (`code`, **bold**, *italic*, [label](href)) safely."""
    tokens: dict[str, str] = {}
    counter = 0

    def stash(html_fragment: str) -> str:
        nonlocal counter
        counter += 1
        key = f"\x00TOK{counter}\x00"
        tokens[key] = html_fragment
        return key

    # Inline code first
    def repl_code(m: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(m.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # Links [label](url)
    def repl_link(m: re.Match[str]) -> str:
        label_raw, url_raw = m.group(1), m.group(2).strip()
        label_html = render_inline_escaped(label_raw, tokens)
        ext = ' target="_blank" rel="noopener"' if url_raw.startswith(("http://", "https://")) and "pwnterm.sh" not in url_raw else ""
        return stash(f'<a href="{html.escape(url_raw, quote=True)}"{ext}>{label_html}</a>')

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_link, text)
    rendered = render_inline_escaped(text, tokens)
    for k, v in tokens.items():
        rendered = rendered.replace(k, v)
    return rendered


def render_inline_escaped(text: str, tokens: dict[str, str]) -> str:
    # Escape the plain text around stashed tokens first, then apply emphasis to
    # the joined string, so **bold `code`** still pairs its markers across a token.
    parts = re.split(r"(\x00TOK\d+\x00)", text)
    esc = "".join(p if p in tokens else html.escape(p) for p in parts)
    esc = re.sub(r"\*\*(?=\S)([^*]+?)(?<=\S)\*\*", r"<strong>\1</strong>", esc)
    esc = re.sub(r"(?<![*\w])\*(?=\S)([^*]+?)(?<=\S)\*(?![*\w])", r"<em>\1</em>", esc)
    return esc


def parse_markdown(md: str, lang: str) -> tuple[str, list[tuple[int, str, str]], str]:
    """Convert Markdown to (html_body, toc_entries[(level, id, plain_title)], clean_md_twin)."""
    lines = md.splitlines()
    out: list[str] = []
    clean_md: list[str] = []
    toc: list[tuple[int, str, str]] = []
    used_ids: set[str] = set()
    copy_label = "Copy" if lang == "en" else "复制"
    copied_label = "Copied" if lang == "en" else "已复制"

    i = 0
    n = len(lines)

    def unique_id(candidate: str) -> str:
        base = candidate
        idx = 2
        while candidate in used_ids:
            candidate = f"{base}-{idx}"
            idx += 1
        used_ids.add(candidate)
        return candidate

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Skip leading H1 in body because page header already renders H1,
        # while preserving it in clean_md.
        if i == 0 and stripped.startswith("# "):
            clean_md.append(line)
            i += 1
            continue

        # Blank line
        if not stripped:
            clean_md.append("")
            i += 1
            continue

        # Card grid block: :::cards ... :::
        if stripped == ":::cards":
            i += 1
            cards: list[tuple[str, str, str, str]] = []
            while i < n and lines[i].strip() != ":::":
                cl = lines[i].strip()
                if cl.startswith("- "):
                    # Format: - [TAG] [Title](url) :: Description
                    m = re.match(r"^-\s+\[([^\]]+)\]\s+\[([^\]]+)\]\(([^)]+)\)\s*::\s*(.+)$", cl)
                    if m:
                        cards.append((m.group(1), m.group(2), m.group(3), m.group(4)))
                        clean_md.append(f"- **[{m.group(2)}]({m.group(3)})** ({m.group(1)}) — {m.group(4)}")
                i += 1
            if i < n and lines[i].strip() == ":::":
                i += 1
            if cards:
                out.append('<div class="doc-grid">')
                for tag, title, href, desc in cards:
                    out.append(
                        f'<a class="doc-card doc-card-link" href="{html.escape(href, quote=True)}">'
                        f'<span class="doc-card-tag">{html.escape(tag)}</span>'
                        f"<h4>{render_inline(title)}</h4>"
                        f"<p>{render_inline(desc)}</p>"
                        f"</a>"
                    )
                out.append("</div>")
            continue

        # Fenced code block
        if stripped.startswith("```"):
            fence_info = stripped[3:].strip()
            clean_md.append(line)
            lang_label = fence_info or ("text" if lang == "en" else "代码")
            m_title = re.match(r'^([a-zA-Z0-9_+-]*)\s+title="([^"]+)"$', fence_info)
            if m_title:
                lang_label = m_title.group(2)
            i += 1
            code_lines: list[str] = []
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                clean_md.append(lines[i])
                i += 1
            if i < n:
                clean_md.append(lines[i])
                i += 1
            code_escaped = html.escape("\n".join(code_lines))
            out.append(
                f'<div class="doc-code">'
                f'<div class="doc-code-bar"><span>{html.escape(lang_label)}</span>'
                f'<button class="doc-code-copy" type="button" data-label="{copy_label}" data-done="{copied_label}">{copy_label}</button></div>'
                f"<pre><code>{code_escaped}</code></pre></div>"
            )
            continue

        # Horizontal rule
        if stripped in ("---", "***"):
            clean_md.append(line)
            out.append('<hr class="doc-hr">')
            i += 1
            continue

        # Headings H2 / H3 / H4
        m_h = re.match(r"^(#{2,4})\s+(.+)$", stripped)
        if m_h:
            level = len(m_h.group(1))
            raw_title = m_h.group(2).strip()
            custom_id = None
            m_id = re.search(r"\s*\{#([a-zA-Z0-9_-]+)\}\s*$", raw_title)
            if m_id:
                custom_id = m_id.group(1)
                raw_title = raw_title[: m_id.start()].strip()
            clean_md.append(f"{'#' * level} {raw_title}")
            hid = unique_id(custom_id or slugify(raw_title))
            plain_title = re.sub(r"`([^`]+)`", r"\1", re.sub(r"\*\*([^*]+)\*\*", r"\1", raw_title))
            if level in (2, 3):
                toc.append((level, hid, plain_title))
            out.append(
                f'<h{level} id="{html.escape(hid, quote=True)}" class="doc-heading doc-h{level}">'
                f'{render_inline(raw_title)}<a class="doc-anchor" href="#{html.escape(hid, quote=True)}" aria-label="Anchor">#</a>'
                f"</h{level}>"
            )
            i += 1
            continue

        # Blockquote / GitHub Alert
        if stripped.startswith(">"):
            q_lines: list[str] = []
            while i < n and lines[i].strip().startswith(">"):
                raw_q = lines[i].strip()[1:]
                if raw_q.startswith(" "):
                    raw_q = raw_q[1:]
                q_lines.append(raw_q)
                clean_md.append(lines[i])
                i += 1
            alert_kind = None
            if q_lines:
                m_al = re.match(r"^\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*(.*)$", q_lines[0])
                if m_al:
                    alert_kind = m_al.group(1)
                    first_rest = m_al.group(2).strip()
                    q_lines = ([first_rest] if first_rest else []) + q_lines[1:]
            body_text = " ".join(x.strip() for x in q_lines if x.strip())
            if alert_kind:
                badge = ALERT_LABELS[lang][alert_kind]
                cls = f"doc-callout doc-callout--{alert_kind.lower()}"
                out.append(f'<div class="{cls}"><strong>{badge}:</strong> {render_inline(body_text)}</div>')
            else:
                out.append(f'<blockquote class="doc-callout">{render_inline(body_text)}</blockquote>')
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()):
            t_lines: list[str] = []
            while i < n and "|" in lines[i].strip():
                t_lines.append(lines[i].strip())
                clean_md.append(lines[i])
                i += 1

            def split_row(r: str) -> list[str]:
                r = r.strip()
                if r.startswith("|"):
                    r = r[1:]
                if r.endswith("|"):
                    r = r[:-1]
                # Allow escaped pipes \|
                cells = re.split(r"(?<!\\)\|", r)
                return [c.strip().replace(r"\|", "|") for c in cells]

            headers = split_row(t_lines[0])
            rows = [split_row(r) for r in t_lines[2:]]
            out.append('<div class="doc-table-wrap"><table class="doc-table"><thead><tr>')
            for h in headers:
                out.append(f"<th>{render_inline(h)}</th>")
            out.append("</tr></thead><tbody>")
            for r in rows:
                out.append("<tr>")
                for idx_c in range(len(headers)):
                    cell = r[idx_c] if idx_c < len(r) else ""
                    out.append(f"<td>{render_inline(cell)}</td>")
                out.append("</tr>")
            out.append("</tbody></table></div>")
            continue

        # Unordered or ordered list
        m_ul = re.match(r"^[-*]\s+(.+)$", stripped)
        m_ol = re.match(r"^\d+\.\s+(.+)$", stripped)
        if m_ul or m_ol:
            is_ordered = bool(m_ol)
            tag = "ol" if is_ordered else "ul"
            pat = re.compile(r"^\d+\.\s+(.+)$") if is_ordered else re.compile(r"^[-*]\s+(.+)$")
            def indent_of(s: str) -> int:
                return len(s.expandtabs(4)) - len(s.expandtabs(4).lstrip())

            base = indent_of(line)
            items: list[list[str]] = []
            while i < n:
                raw = lines[i]
                cur = raw.strip()
                m_item = pat.match(cur)
                if m_item and indent_of(raw) <= base + 1:
                    clean_md.append(raw)
                    content_indent = indent_of(raw) + len(cur) - len(m_item.group(1))
                    body = [m_item.group(1)]
                    i += 1
                    # Everything indented past the marker belongs to this item:
                    # wrapped text, nested lists and fenced code blocks.
                    in_fence = False
                    while i < n:
                        nxt = lines[i].expandtabs(4)
                        if in_fence or (nxt.strip() and indent_of(nxt) > base):
                            if nxt.strip().startswith("```"):
                                in_fence = not in_fence
                            clean_md.append(lines[i])
                            body.append(nxt[min(indent_of(nxt), content_indent):] if nxt.strip() else "")
                            i += 1
                            continue
                        if not nxt.strip():
                            j = i + 1
                            while j < n and not lines[j].strip():
                                j += 1
                            if j < n and indent_of(lines[j]) > base:
                                clean_md.append("")
                                body.append("")
                                i += 1
                                continue
                        break
                    items.append(body)
                elif not cur and i + 1 < n and pat.match(lines[i + 1].strip()):
                    clean_md.append("")
                    i += 1
                else:
                    break
            out.append(f'<{tag} class="doc-list">')
            for body in items:
                simple = all(
                    b.strip() and not b.strip().startswith("```") and not re.match(r"^([-*]|\d+\.)\s+", b.strip())
                    for b in body[1:]
                )
                if simple:
                    out.append(f"<li>{render_inline(' '.join(b.strip() for b in body))}</li>")
                else:
                    inner_html, _, _ = parse_markdown("\n".join(body), lang)
                    out.append(f"<li>{inner_html}</li>")
            out.append(f"</{tag}>")
            continue

        # Paragraph
        p_lines: list[str] = []
        while i < n:
            cur = lines[i].strip()
            if (
                not cur
                or cur == ":::cards"
                or cur.startswith(("```", "## ", "### ", "#### ", ">", "- ", "* "))
                or cur in ("---", "***")
                or re.match(r"^\d+\.\s+", cur)
                or ("|" in cur and i + 1 < n and re.match(r"^\|?[\s:-]+\|[\s|:-]+$", lines[i + 1].strip()))
            ):
                break
            clean_md.append(lines[i])
            p_lines.append(cur)
            i += 1
        out.append(f"<p>{render_inline(' '.join(p_lines))}</p>")

    return "\n".join(out), toc, "\n".join(clean_md).strip() + "\n"


def build_sidebar(current: DocPage, lang: str) -> str:
    groups: dict[str, list[DocPage]] = {}
    for p in PAGES:
        g = p.group_en if lang == "en" else p.group_zh
        groups.setdefault(g, []).append(p)

    filter_ph = "Filter 18 chapters..." if lang == "en" else "筛选 18 篇技术文档..."
    parts = [
        '<div class="docs-filter-wrap">',
        f'<input type="search" class="docs-filter" placeholder="{filter_ph}" aria-label="{filter_ph}">',
        "</div>",
    ]
    for g_name, g_pages in groups.items():
        parts.append('<div class="docs-nav-group">')
        parts.append(f'<div class="docs-nav-group-title">{html.escape(g_name)}</div>')
        parts.append('<ul class="docs-nav-list">')
        for p in g_pages:
            href = p.url_path(lang)
            label = p.short_en if lang == "en" else p.short_zh
            active = ' class="active" aria-current="page"' if p.slug == current.slug else ""
            parts.append(f'<li><a href="{href}"{active}>{html.escape(label)}</a></li>')
        parts.append("</ul></div>")
    return "\n".join(parts)


def render_page_html(idx: int, page: DocPage, body_html: str, toc: list[tuple[int, str, str]], lang: str) -> str:
    is_en = lang == "en"
    html_lang = "en" if is_en else "zh-CN"
    title = page.title_en if is_en else page.title_zh
    group = page.group_en if is_en else page.group_zh
    desc = page.desc_en if is_en else page.desc_zh
    url_en = f"https://pwnterm.sh{page.url_path('en')}"
    url_zh = f"https://pwnterm.sh{page.url_path('zh')}"
    canonical = url_en if is_en else url_zh
    md_rel = page.md_path(lang)
    home_href = "/" if is_en else "/zh/"
    docs_root = "/docs/" if is_en else "/zh/docs/"

    full_title = (
        f"{title} — PwnTerm v{VERSION} Docs"
        if page.slug != "index"
        else (
            f"PwnTerm v{VERSION} Documentation — Architecture, Oracles, Browser, Fleet & Plugin Sandbox"
            if is_en
            else f"PwnTerm v{VERSION} 技术文档 — 架构、真值验证器、受控浏览器、多机集群与插件沙箱"
        )
    )

    json_ld = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "TechArticle",
            "headline": full_title,
            "description": desc,
            "url": canonical,
            "inLanguage": html_lang,
            "version": VERSION,
            "isPartOf": {
                "@type": "WebSite",
                "@id": "https://pwnterm.sh/#website",
                "name": "PwnTerm",
                "url": "https://pwnterm.sh/",
            },
            "author": {"@type": "Organization", "name": "PwnTerm"},
        },
        ensure_ascii=False,
        indent=2,
    )

    sidebar_html = build_sidebar(page, lang)

    onpage_title = "On this page" if is_en else "本页目录"
    toc_items = []
    for lvl, hid, htitle in toc:
        sub_cls = ' class="is-sub"' if lvl == 3 else ""
        toc_items.append(f'<li{sub_cls}><a href="#{html.escape(hid, quote=True)}">{html.escape(htitle)}</a></li>')
    toc_html = "\n".join(toc_items)

    # Prev / Next navigation
    prev_page = PAGES[idx - 1] if idx > 0 else None
    next_page = PAGES[idx + 1] if idx + 1 < len(PAGES) else None
    pager_parts = ['<nav class="docs-pager" aria-label="Pagination">']
    if prev_page:
        p_lbl = "Previous" if is_en else "上一篇"
        p_title = prev_page.title_en if is_en else prev_page.title_zh
        pager_parts.append(
            f'<a class="docs-pager-card is-prev" href="{prev_page.url_path(lang)}">'
            f"<span>← {p_lbl}</span><strong>{html.escape(p_title)}</strong></a>"
        )
    else:
        pager_parts.append("<div></div>")
    if next_page:
        n_lbl = "Next" if is_en else "下一篇"
        n_title = next_page.title_en if is_en else next_page.title_zh
        pager_parts.append(
            f'<a class="docs-pager-card is-next" href="{next_page.url_path(lang)}">'
            f"<span>{n_lbl} →</span><strong>{html.escape(n_title)}</strong></a>"
        )
    pager_parts.append("</nav>")
    pager_html = "\n".join(pager_parts)

    nav_links = (
        f'<a href="/#features">Features</a>'
        f'<a href="/#compare">Compare</a>'
        f'<a href="/#models">Models</a>'
        f'<a href="/#faq">FAQ</a>'
        f'<a href="/docs/" class="nav-docs is-current">Docs</a>'
        if is_en
        else f'<a href="/zh/#features">能力</a>'
        f'<a href="/zh/#compare">对比</a>'
        f'<a href="/zh/#models">模型</a>'
        f'<a href="/zh/#faq">常见问题</a>'
        f'<a href="/zh/docs/" class="nav-docs is-current">文档</a>'
    )

    lang_summary = (
        '<summary aria-label="Language: English"><svg class="lang-globe" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.25"/><path d="M2.75 12h18.5M12 2.75c2.5 2.6 3.75 5.68 3.75 9.25S14.5 18.65 12 21.25M12 2.75C9.5 5.35 8.25 8.43 8.25 12S9.5 18.65 12 21.25"/></svg><span class="lang-full">English</span><span class="lang-code">EN</span><svg class="lang-chev" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4.5 6 7.5 9 4.5"/></svg></summary>'
        if is_en
        else '<summary aria-label="语言：简体中文"><svg class="lang-globe" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="9.25"/><path d="M2.75 12h18.5M12 2.75c2.5 2.6 3.75 5.68 3.75 9.25S14.5 18.65 12 21.25M12 2.75C9.5 5.35 8.25 8.43 8.25 12S9.5 18.65 12 21.25"/></svg><span class="lang-full">简体中文</span><span class="lang-code">CN</span><svg class="lang-chev" width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 4.5 6 7.5 9 4.5"/></svg></summary>'
    )
    en_curr = ' aria-current="page"' if is_en else ""
    zh_curr = ' aria-current="page"' if not is_en else ""
    skip_txt = "Skip to content" if is_en else "跳到正文"
    mobile_pages_lbl = f"Browse all {len(PAGES)} docs pages" if is_en else f"浏览全部 {len(PAGES)} 篇文档目录"
    mobile_toc_lbl = "On this page" if is_en else "本页章节跳转"
    md_lbl = "Markdown" if is_en else "Markdown 纯文本"
    edit_lbl = "Changelog ↗" if is_en else "更新日志 ↗"
    footer_note = (
        f"<strong>PwnTerm v{VERSION}</strong> — Free &amp; open source (MIT). For authorized security testing only."
        if is_en
        else f"<strong>PwnTerm v{VERSION}</strong> — 免费开源（MIT）。请仅在获得明确授权的目标上使用。"
    )
    alt_lang_link = (
        f'<a href="{page.url_path("zh")}" hreflang="zh-CN" lang="zh-CN">简体中文</a>'
        if is_en
        else f'<a href="{page.url_path("en")}" hreflang="en" lang="en">English</a>'
    )

    return f"""<!DOCTYPE html>
<html lang="{html_lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(full_title)}</title>
  <meta name="description" content="{html.escape(desc, quote=True)}">
  <meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
  <meta name="theme-color" content="#efede8" media="(prefers-color-scheme: light)">
  <meta name="theme-color" content="#15161b" media="(prefers-color-scheme: dark)">
  <meta name="author" content="PwnTerm Contributors">

  <link rel="canonical" href="{canonical}">
  <link rel="alternate" hreflang="en" href="{url_en}">
  <link rel="alternate" hreflang="zh-CN" href="{url_zh}">
  <link rel="alternate" hreflang="x-default" href="{url_en}">
  <link rel="alternate" type="text/markdown" href="{md_rel}" title="Markdown">
  <link rel="ai-catalog" type="application/ai-catalog+json" href="/.well-known/ai-catalog.json">
  <link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">

  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Doto:ROND,wght@100,700&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap" media="print" onload="this.media='all'">
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Doto:ROND,wght@100,700&family=IBM+Plex+Mono:wght@400;500;600&family=IBM+Plex+Sans:wght@400;500;600&display=swap"></noscript>
  <link rel="stylesheet" href="/styles.css">

  <meta property="og:type" content="article">
  <meta property="og:site_name" content="PwnTerm Docs">
  <meta property="og:title" content="{html.escape(full_title, quote=True)}">
  <meta property="og:description" content="{html.escape(desc, quote=True)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="https://pwnterm.sh/og-image-19617851e8d0.png">
  <meta property="og:locale" content="{'en_US' if is_en else 'zh_CN'}">
  <meta property="og:locale:alternate" content="{'zh_CN' if is_en else 'en_US'}">

  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{html.escape(full_title, quote=True)}">
  <meta name="twitter:description" content="{html.escape(desc, quote=True)}">
  <meta name="twitter:image" content="https://pwnterm.sh/og-image-19617851e8d0.png">

  <script type="application/ld+json">
{json_ld}
  </script>
</head>
<body class="is-docs-page">
  <a class="skip-link" href="#main">{skip_txt}</a>

  <header class="site-header">
    <div class="docs-wrap nav">
      <a href="{home_href}" class="brand" aria-label="PwnTerm">PwnTerm</a>
      <nav class="nav-links" aria-label="Primary">
        {nav_links}
      </nav>
      <div class="nav-actions">
        <details class="lang">
          {lang_summary}
          <ul class="lang-menu">
            <li><a href="{page.url_path('en')}" hreflang="en" lang="en"{en_curr}>English<span>EN</span></a></li>
            <li><a href="{page.url_path('zh')}" hreflang="zh-CN" lang="zh-CN"{zh_curr}>简体中文<span>CN</span></a></li>
          </ul>
        </details>
        <a href="https://github.com/expiol/pwnterm" class="nav-gh" target="_blank" rel="noopener">GitHub</a>
      </div>
    </div>
  </header>

  <main id="main" class="docs-wrap docs-three-col">
    <aside class="docs-sidebar" aria-label="Documentation navigation">
      {sidebar_html}
    </aside>

    <article class="docs-article">
      <div class="docs-mobile-bars">
        <details class="docs-mobile-toc">
          <summary>{mobile_pages_lbl}</summary>
          <div class="docs-mobile-nav-inner">
            {sidebar_html}
          </div>
        </details>
        {f'<details class="docs-mobile-toc"><summary>{mobile_toc_lbl}</summary><ul>{toc_html}</ul></details>' if toc_html else ''}
      </div>

      <header class="docs-page-head">
        <div class="docs-breadcrumb">
          <a href="{docs_root}">{'Docs' if is_en else '技术文档'}</a>
          <span>/</span>
          <span>{html.escape(group)}</span>
          <span class="docs-ver-pill">v{VERSION}</span>
        </div>
        <h1>{html.escape(title)}</h1>
        <p class="docs-page-desc">{html.escape(desc)}</p>
        <div class="docs-page-actions">
          <a href="{md_rel}" type="text/markdown">{md_lbl}</a>
          <a href="https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md" target="_blank" rel="noopener">{edit_lbl}</a>
        </div>
      </header>

      <div class="docs-prose">
{body_html}
      </div>

      {pager_html}
    </article>

    <aside class="docs-onpage" aria-label="{onpage_title}">
      <div class="docs-toc-title">{onpage_title}</div>
      <ul class="docs-toc-list">
        {toc_html}
      </ul>
    </aside>
  </main>

  <footer class="site-footer">
    <div class="docs-wrap footer-inner">
      <p>{footer_note}</p>
      <nav class="footer-links" aria-label="Footer">
        <a href="{home_href}">{'Home' if is_en else '首页'}</a>
        <a href="{docs_root}">{'Docs' if is_en else '文档总览'}</a>
        <a href="{md_rel}">Docs.md</a>
        <a href="https://github.com/expiol/pwnterm" target="_blank" rel="noopener">GitHub</a>
        <a href="https://github.com/expiol/pwnterm/releases" target="_blank" rel="noopener">{'Releases' if is_en else '版本下载'}</a>
        <a href="/llms.txt">llms.txt</a>
        {alt_lang_link}
      </nav>
    </div>
  </footer>

  <script src="/site.js" defer></script>
</body>
</html>
"""


def write_meta_files() -> None:
    # 1. sitemap.xml
    sm = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"',
        '        xmlns:xhtml="http://www.w3.org/1999/xhtml">',
        f"""  <url>
    <loc>https://pwnterm.sh/</loc>
    <lastmod>{LASTMOD}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>1.0</priority>
    <xhtml:link rel="alternate" hreflang="en" href="https://pwnterm.sh/"/>
    <xhtml:link rel="alternate" hreflang="zh-CN" href="https://pwnterm.sh/zh/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://pwnterm.sh/"/>
  </url>
  <url>
    <loc>https://pwnterm.sh/zh/</loc>
    <lastmod>{LASTMOD}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
    <xhtml:link rel="alternate" hreflang="en" href="https://pwnterm.sh/"/>
    <xhtml:link rel="alternate" hreflang="zh-CN" href="https://pwnterm.sh/zh/"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="https://pwnterm.sh/"/>
  </url>""",
    ]
    for p in PAGES:
        en_u = f"https://pwnterm.sh{p.url_path('en')}"
        zh_u = f"https://pwnterm.sh{p.url_path('zh')}"
        prio_en = "0.9" if p.slug == "index" else "0.8"
        prio_zh = "0.85" if p.slug == "index" else "0.75"
        for loc, prio in ((en_u, prio_en), (zh_u, prio_zh)):
            sm.append(
                f"""  <url>
    <loc>{loc}</loc>
    <lastmod>{LASTMOD}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>{prio}</priority>
    <xhtml:link rel="alternate" hreflang="en" href="{en_u}"/>
    <xhtml:link rel="alternate" hreflang="zh-CN" href="{zh_u}"/>
    <xhtml:link rel="alternate" hreflang="x-default" href="{en_u}"/>
  </url>"""
            )
    sm.append("</urlset>\n")
    (PUBLIC / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")

    # 2. _headers
    hdr = [
        """/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: DENY
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=()
  Strict-Transport-Security: max-age=31536000; includeSubDomains; preload

https://:project.pages.dev/*
  X-Robots-Tag: noindex

https://:version.:project.pages.dev/*
  X-Robots-Tag: noindex

/install.sh
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=300

/install.ps1
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=300

/assets/*
  Cache-Control: public, max-age=604800, immutable

/og-image.png
  Cache-Control: public, max-age=604800

/og-image-19617851e8d0.png
  Cache-Control: public, max-age=604800, immutable

/favicon.svg
  Cache-Control: public, max-age=604800

/llms.txt
  Content-Type: text/plain; charset=utf-8
  Cache-Control: public, max-age=3600
  Access-Control-Allow-Origin: *

/
  Link: </index.md>; rel="alternate"; type="text/markdown", </.well-known/ai-catalog.json>; rel="ai-catalog"; type="application/ai-catalog+json", </llms.txt>; rel="alternate"; type="text/plain"

/zh/
  Link: </zh/index.md>; rel="alternate"; type="text/markdown", </.well-known/ai-catalog.json>; rel="ai-catalog"; type="application/ai-catalog+json", </llms.txt>; rel="alternate"; type="text/plain"

/index.md
  Content-Type: text/markdown; charset=utf-8
  Cache-Control: public, max-age=3600
  Access-Control-Allow-Origin: *
  X-Robots-Tag: noindex
  Link: <https://pwnterm.sh/>; rel="canonical"

/zh/index.md
  Content-Type: text/markdown; charset=utf-8
  Cache-Control: public, max-age=3600
  Access-Control-Allow-Origin: *
  X-Robots-Tag: noindex
  Link: <https://pwnterm.sh/zh/>; rel="canonical"
"""
    ]
    for p in PAGES:
        for lg in ("en", "zh"):
            u = p.url_path(lg)
            m = p.md_path(lg)
            hdr.append(
                f'{u}\n  Link: <{m}>; rel="alternate"; type="text/markdown", </.well-known/ai-catalog.json>; rel="ai-catalog"; type="application/ai-catalog+json", </llms.txt>; rel="alternate"; type="text/plain"\n'
            )
            hdr.append(
                f'{m}\n  Content-Type: text/markdown; charset=utf-8\n  Cache-Control: public, max-age=3600\n  Access-Control-Allow-Origin: *\n  X-Robots-Tag: noindex\n  Link: <https://pwnterm.sh{u}>; rel="canonical"\n'
            )
    hdr.append(
        """/.well-known/ai-catalog.json
  Content-Type: application/ai-catalog+json
  Cache-Control: public, max-age=3600
  Access-Control-Allow-Origin: *

/sitemap.xml
  Cache-Control: public, max-age=3600
"""
    )
    (PUBLIC / "_headers").write_text("\n".join(hdr), encoding="utf-8")

    # 3. llms.txt
    llms = [
        "# PwnTerm Documentation",
        "",
        f"> Remembers the engagement, locks your proxy and scope, and backs every finding with oracle-verified proof. Open-source red-team CLI agent (v{VERSION}) for macOS, Linux and Windows. Free, MIT license.",
        "",
        "```sh",
        "curl -fsSL https://pwnterm.sh/install.sh | sh",
        "irm https://pwnterm.sh/install.ps1 | iex",
        "```",
        "",
        "## English Documentation (18 Chapters)",
        "",
    ]
    cur_group = ""
    for p in PAGES:
        if p.group_en != cur_group:
            cur_group = p.group_en
            llms.append(f"### {cur_group}\n")
        llms.append(f"- [{p.title_en}](https://pwnterm.sh{p.md_path('en')}): {p.desc_en}")
        llms.append("")
    llms.append("## 简体中文技术文档 (18 篇)\n")
    cur_group_zh = ""
    for p in PAGES:
        if p.group_zh != cur_group_zh:
            cur_group_zh = p.group_zh
            llms.append(f"### {cur_group_zh}\n")
        llms.append(f"- [{p.title_zh}](https://pwnterm.sh{p.md_path('zh')}): {p.desc_zh}")
        llms.append("")
    llms.extend(
        [
            "## Landing Pages & Installers",
            "",
            "- [Homepage (Markdown)](https://pwnterm.sh/index.md)",
            "- [首页 (Markdown, 简体中文)](https://pwnterm.sh/zh/index.md)",
            "- [GitHub Repository](https://github.com/expiol/pwnterm)",
            "- [Changelog](https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md)",
            "- [install.sh](https://pwnterm.sh/install.sh)",
            "- [install.ps1](https://pwnterm.sh/install.ps1)",
            "",
        ]
    )
    (PUBLIC / "llms.txt").write_text("\n".join(llms), encoding="utf-8")

    # 4. .well-known/ai-catalog.json
    entries = [
        {
            "identifier": "urn:air:pwnterm.sh:site:llms-txt",
            "displayName": "PwnTerm llms.txt",
            "type": "text/plain",
            "url": "https://pwnterm.sh/llms.txt",
            "description": "Complete 18-chapter bilingual documentation index and install commands.",
        },
        {
            "identifier": "urn:air:pwnterm.sh:home.en:markdown",
            "displayName": "PwnTerm homepage (Markdown, English)",
            "type": "text/markdown",
            "url": "https://pwnterm.sh/index.md",
            "description": "Landing page in Markdown.",
        },
        {
            "identifier": "urn:air:pwnterm.sh:home.zh-cn:markdown",
            "displayName": "PwnTerm 首页 (Markdown, 简体中文)",
            "type": "text/markdown",
            "url": "https://pwnterm.sh/zh/index.md",
            "description": "中文首页 Markdown 版本。",
        },
    ]
    for p in PAGES:
        entries.append(
            {
                "identifier": f"urn:air:pwnterm.sh:docs.{p.slug}.en:markdown",
                "displayName": f"{p.title_en} (Docs Markdown)",
                "type": "text/markdown",
                "url": f"https://pwnterm.sh{p.md_path('en')}",
                "description": p.desc_en,
            }
        )
        entries.append(
            {
                "identifier": f"urn:air:pwnterm.sh:docs.{p.slug}.zh-cn:markdown",
                "displayName": f"{p.title_zh} (中文技术文档 Markdown)",
                "type": "text/markdown",
                "url": f"https://pwnterm.sh{p.md_path('zh')}",
                "description": p.desc_zh,
            }
        )
    entries.extend(
        [
            {
                "identifier": "urn:air:pwnterm.sh:pwnterm.install-sh:installer",
                "displayName": "PwnTerm CLI installer (macOS / Linux)",
                "type": "text/x-shellscript",
                "url": "https://pwnterm.sh/install.sh",
                "description": "POSIX shell installer: curl -fsSL https://pwnterm.sh/install.sh | sh",
            },
            {
                "identifier": "urn:air:pwnterm.sh:pwnterm.install-ps1:installer",
                "displayName": "PwnTerm CLI installer (Windows)",
                "type": "text/plain",
                "url": "https://pwnterm.sh/install.ps1",
                "description": "PowerShell installer: irm https://pwnterm.sh/install.ps1 | iex",
            },
        ]
    )
    catalog = {
        "specVersion": "0.9",
        "host": {"displayName": "PwnTerm", "identifier": "https://pwnterm.sh"},
        "entries": entries,
    }
    (PUBLIC / ".well-known/ai-catalog.json").write_text(
        json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main() -> None:
    missing: list[str] = []
    for lang in ("en", "zh"):
        for p in PAGES:
            src = DOCS_SRC / lang / f"{p.slug}.md"
            if not src.is_file():
                missing.append(str(src.relative_to(ROOT)))
    if missing:
        print(f"[FAIL] Missing {len(missing)} Markdown doc sources:", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        sys.exit(1)

    total_lines = 0
    for lang in ("en", "zh"):
        for idx, page in enumerate(PAGES):
            src = DOCS_SRC / lang / f"{page.slug}.md"
            raw_md = src.read_text(encoding="utf-8")
            total_lines += len(raw_md.splitlines())
            body_html, toc, clean_md = parse_markdown(raw_md, lang)
            page_html = render_page_html(idx, page, body_html, toc, lang)
            out_dir = page.out_dir(lang)
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "index.html").write_text(page_html, encoding="utf-8")
            meta_header = (
                f"> Canonical HTML: https://pwnterm.sh{page.url_path(lang)} | "
                f"Full index: https://pwnterm.sh/llms.txt\n\n"
            )
            (out_dir / "index.md").write_text(meta_header + clean_md, encoding="utf-8")

    write_meta_files()
    print(f"[OK] Built {len(PAGES) * 2} HTML doc pages + {len(PAGES) * 2} Markdown twins ({total_lines} source lines).")


if __name__ == "__main__":
    main()
