# 什么是 PwnTerm？

PwnTerm 是一个开源、单二进制分发的终端安全评估与红队工程运行时（当前版本 `v3.5.1`，MIT 许可）。它将 20+ 主流大模型推理能力约束在纯 Go 编写的确定性安全引擎之上，专为**获得授权的渗透测试、多租户 API 权限审计、现代 Web 应用评估以及多跳板机协同测试**而构建。

> [!IMPORTANT]
> 通用编程 Agent（如 Claude Code、Codex、Pi、Cursor）围绕“修改本地代码文件与查看 Git Diff”设计。直接拿来做安全测试时，普遍存在四大硬伤：**上下文压缩后忘掉已测资产与死路、代理掉线回退直连暴露真实 IP、被扫描器海量原始输出刷爆上下文、把未经复核的模型口头猜测当成严重漏洞上报**。PwnTerm 从底层存储、网络网关、确定性验证器到内核沙箱逐一解决了这些问题。

## 18 篇技术文档导航地图

本站按五大模块组织了完整的架构与操作员参考手册，可通过左侧导航栏（支持即时关键词筛选）或下方卡片直达：

:::cards
- [快速开始] [安装与第一场评估任务](/zh/docs/install-and-first-task/) :: 5 分钟完成单二进制安装、代理/模型首次引导，跑通第一场带真值验证的授权测试。
- [快速开始] [工作原理：四阶段闭环](/zh/docs/how-it-works/) :: 理解定界路由、探测蒸馏、在线真值核验、交付重放闭环，以及三档提示词姿态与按需工具挂载。
- [核心架构] [系统架构与 SQLite 攻防世界图](/zh/docs/architecture/) :: 深入 Go 模块分层、platform.db v19 数据表关系、6 类扫描蒸馏器与抗损压缩回注。
- [核心架构] [授权规则 RoE、目标门禁与命名代理](/zh/docs/egress-and-proxies/) :: 套接字层边界拦截、通配符新主机 Target Gate 审批、全局代理熔断与 v3.2 任务级多代理路由。
- [核心架构] [服务端真值、在线验证器与证据胶囊](/zh/docs/verification-and-proof/) :: 严格区分候选线索与正式漏洞，详解三大内置验证器、防 SPA 软 200 负对照与免凭证胶囊重放。
- [核心架构] [11 套战术 Playbook 与覆盖率矩阵](/zh/docs/playbooks-and-coverage/) :: 按需触发 11 类漏洞狩猎手册（含 OWASP LLM 红队），自动追踪 OpenAPI 接口 × 角色覆盖账本。
- [工作台与多机集群] [受控 Chrome 浏览器工作台](/zh/docs/browser-workbench/) :: 走范围网关的原生 Go CDP 浏览器：持久化配置、HttpOnly Cookie、本地录屏回放与 Web 人工接管租约。
- [工作台与多机集群] [/remote 工作台与免密钥多机集群](/zh/docs/remote-and-fleet/) :: 零模型密钥下放：统管本机、公网 VPS 与 SSH 零端口内网跳板机，支持 node+via 二跳穿透与双端审计。
- [插件与系统沙箱] [插件平台架构与系统内核沙箱](/zh/docs/plugins-overview/) :: 四层插件授权门禁、真实 C2（Caldera/Sliver）配置与 0600 密钥仓、Agent 搜索/提议安装与实时审批，以及 Seatbelt / bubblewrap 沙箱。
- [参考附录] [附录 A & B：配置、路径、CLI 与 67 个工具](/zh/docs/reference-commands-and-tools/) :: ~/.pwnterm 全路径字典、config.json 规范、24 个 CLI 子命令与 67 个内置工具速查手册。
:::

## 核心概念速览

| 核心原语 | 在 PwnTerm 中的职责 | 存储位置 / 操作入口 |
| --- | --- | --- |
| **评估任务 (`PWN-N`)** | 顶层隔离单元，绑定授权范围、RoE 版本、代理策略、多角色凭证、资产、假设、漏洞与成本预算。 | `platform.db` (`tasks`)、`/task`、`pwnterm task` |
| **攻防世界图 (World Graph)** | 跨上下文压缩持久保存主机、路由模板、服务、角色身份、假设依赖、门禁反证、证据与拓扑边的关系型图谱。 | `~/.pwnterm/platform.db` (纯 Go WAL SQLite, `0600`) |
| **交战规则 (RoE)** | 不可篡改、带版本号与 SHA-256 摘要的授权策略，约束域名/CIDR、禁测路径、端口、速率、时间窗与紧急停机开关。 | `/roe`、`--roe <file>`、`internal/egress` |
| **新目标门禁 (Target Gate)** | 在通配符范围（如 `*.acme.test`）下自动挂起新发现的子域名，未经操作员批准前禁止发包（拒绝永久生效）。 | `/targets`、`pwnterm target list\|approve\|deny` |
| **命名代理配置 (Proxy Profiles)** | 操作员在 `config.json` 定义的多套 HTTP/SOCKS5 隧道（如 `burp`、`wg-exit`），支持按任务或单次调用绑定且独立断连熔断。 | `config.json` (`proxyProfiles`)、`/proxy` |
| **确定性验证器 (Oracles)** | 不依赖 LLM 的纯 Go 实时 HTTP 验证器（`bola-diff`、`unauth-exposure`、`auth-boundary`），自带随机路径负对照防软 200 误报。 | `run_oracle`、`internal/verify` |
| **证据胶囊 (`Proof Capsule v1`)** | 零凭证落盘、SHA-256 签封的可移植回归验证文件（`pcap_<24hex>`），支持修复后一键执行 `pwnterm proof replay` 复核。 | `pwnterm proof export`、`pwnterm proof replay` |
| **受控浏览器 (Controlled Browser)** | 强制经由范围网关出网的原生 Go CDP Chrome 引擎，支持命名持久化登录态、HAR/控制台采集、本地录屏与 Web 5 分钟接管租约。 | `browser`、`browser_agent`、`/remote` |
| **免密钥边缘节点 (`drone`)** | 不存放任何 LLM API Key 与数据库的无状态远端执行器，支持 SSH 零端口 `--stdio` 托管或 TLS 1.3 指纹锁定反向连接。 | `pwnterm drone`、`pwnterm node`、`pwnterm hub` |
| **签名插件与内核沙箱** | 含战术包、纯占位符报告包、只读 MCP 与逐次审批 `pwnterm-c2/1` 桥接器；第三方二进制强制运行于 Seatbelt / `bubblewrap` 沙箱。 | `pwnterm plugin`、`/plugin`、`plugin-lock.json` |

## 与通用编程 Agent 及传统扫描器的本质对比

| 维度 | 通用编程 Agent (`Claude Code` / `Codex` / `Pi`) | 传统自动化扫描器 (`Nuclei` / `ZAP`) | **PwnTerm (`v3.5.1`)** |
| --- | --- | --- | --- |
| **状态与记忆模型** | 纯聊天上下文 + 本地 Git 工作区 | 离散 JSONL / XML 扫描输出文件 | **事务级 SQLite 攻防世界图 + SHA-256 内容寻址冷归档库** |
| **长对话压缩 (`/compact`)** | 文本摘要丢失已探测路由、角色凭证与排除死路 | 无多轮推理上下文 | **压缩前刷盘结构化事实，压缩后从数据库确定性回注任务快照** |
| **范围与真实 IP 保护** | 靠 `HTTP_PROXY` 环境变量，子进程易绕过或断连直连 | 仅目标列表参数，无通配符动态审批门禁 | **Go 套接字层出口网关 + 通配符 Target Gate + 代理掉线即锁死** |
| **多身份越权验证** | 每轮手写临时 `curl` 脚本，易漏对比组 | 静态规则模板不懂业务多角色权限 | **持久化 `identities` 角色库 + 一键 `traffic_replay_matrix` + `bola-diff` 验证器** |
| **漏洞权威定级** | 模型口头宣称“发现严重越权”即算结论 | 静态匹配易被 SPA 软 200 页面刷出大量误报 | **服务端真值隔离：`candidate`（候选）vs `control`（门禁反证）vs `verified`（真值）** |
| **现代前端与复杂登录** | 外挂 Playwright MCP 脱离代理熔断与范围管控 | 无头爬虫遇到 SSO / 硬件 MFA 即中断 | **走范围网关的原生 Go CDP 受控浏览器 + Web 界面一键人工接管** |
| **跨跳板机多机协同** | 需将昂贵 API Key 拷入远端跳板机 | 手工拼装多级 `proxychains` | **主控独占模型密钥；无状态 `pwnterm drone` 走 SSH 零端口或 TLS 指纹锁定接入** |
| **插件与工具扩展安全** | 宿主机裸跑任意脚本与高危读写 MCP | 固定 YAML 模板 DSL | **Ed25519 签名 `.pwnterm-plugin` 单文件包 + 任务级授权 + Seatbelt / `bwrap` 内核沙箱** |

## 九大技术支柱快速锚点

以下小节与 GitHub README 及 CLI 帮助链接保持锚点一一对应，并指向各自的深度专章：

### 01. 快速开始与对话式 CLI {#quickstart}

一条命令即可在 macOS/Linux（`curl -fsSL https://pwnterm.sh/install.sh | sh`）或 Windows（`irm https://pwnterm.sh/install.ps1 | iex`）完成 SHA-256 校验安装，输入 `pwnterm` 启动首次向导配置代理与任意模型。完整步骤见 [安装与第一场评估任务](/zh/docs/install-and-first-task/) 与 [日常使用手册](/zh/docs/everyday-use/)。

### 02. 攻防世界图与上下文压缩 {#architecture}

全部持久化数据收纳于 `~/.pwnterm/`（`0700`）下的 `platform.db`（WAL SQLite，`0600`）。`subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei` 的海量原始输出自动归档冷存储并蒸馏为结构化资产。详见 [系统总体架构与 SQLite 攻防世界图](/zh/docs/architecture/)。

### 03. 范围门禁与命名代理路由 {#egress}

所有 HTTP 探针、多身份矩阵、`WebFetch`、`Bash` 回环代理、持久 PTY 会话与受控 Chrome 均经由 `internal/egress` 出网，内置云元数据防重绑定校验（`ValidateDialIP`）、通配符 Target Gate 与 v3.2 任务级命名代理熔断。详见 [授权规则 RoE、目标门禁与命名代理路由](/zh/docs/egress-and-proxies/)。

### 04. 真值体系、验证器与证据胶囊 {#verification}

模型调用 `report_finding` 默认仅记为 `candidate` 候选；唯有通过 `pwnterm evidence verify` 操作员确认或内置实时验证器（`bola-diff`、`unauth-exposure`，含 `nc-<16hex>` 随机路径负对照）签发收据后才晋升为 `verified` 正式漏洞，并可导出零凭证 `pwnterm.proof-capsule/1` 供修复回归重放。详见 [服务端真值、确定性验证器与证据胶囊](/zh/docs/verification-and-proof/)。

### 05. 战术 Playbook 与覆盖率矩阵 {#playbooks}

二进制内置 11 套按需触发的 MIT 漏洞狩猎 Playbook（闲置上下文开销 ≤500 tokens）以及支持 OpenAPI 3 / Swagger 2 自动导入的 `(method, path_template) × role` 覆盖率账本。详见 [11 套漏洞挖掘 Playbook 与接口覆盖率矩阵](/zh/docs/playbooks-and-coverage/)。

### 06. 受控浏览器工作台 {#browser-fleet}

内置 `browser` 与 `browser_agent` 驱动强制走范围网关的 Chrome 实例（`--proxy-bypass-list=<-loopback>`），支持命名持久化 Profile、`HttpOnly` Cookie 提取、HAR/控制台采集、本地 300 帧录屏回放与 Web 端 5 分钟人工接管租约。详见 [受控 Chrome 浏览器工作台](/zh/docs/browser-workbench/)。

### 07. 免密钥分布式多机集群 {#fleet}

默认零监听端口；按需开启 `/remote` 或独立部署 `pwnterm hub`，即可在同一工作台查看任务看板、资产地图、证据库与多机分屏实时终端，并通过 SSH 零端口 `--stdio` 或 TLS 指纹锁定调度免密钥 `pwnterm drone` 节点（支持 `node` + `via` 二跳穿透与双端审计）。详见 [Web 工作台与免密钥分布式集群](/zh/docs/remote-and-fleet/) 与 [假设依赖图调度与子 Agent](/zh/docs/orchestration-and-subagents/)。

### 08. 真实 C2、MCP 与沙箱插件 (`v3.5.1`) {#plugins}

扩展真实 Caldera/Sliver C2 适配器、只读 MCP（`mcp__<id>__<tool>`）及 playbook/report 内容包。`pwnterm plugin setup` 配置真实 endpoint、隐藏式询问 API Key，并存入 `0600` 的 `~/.pwnterm/plugin-env/` 密钥仓。Agent 可以搜索目录（`plugin_search`）并提议 bundled 安装（`plugin_install`），但每次安装都必须操作员实时审批；密钥从不交给模型。第三方二进制插件强制验签并只在 macOS Seatbelt 或 Linux `bubblewrap` 沙箱中运行。详见 [插件平台总览](/zh/docs/plugins-overview/)、[开发与打包自定义插件](/zh/docs/plugins-authoring/) 与 [OS 内核级沙箱](/zh/docs/os-sandbox/)。

### 09. 不可信目标隔离与基准评测 {#security}

目标返回内容自动剥离危险 ANSI/OSC 终端控制序列并施加污点围栏，`~/.pwnterm` 与宿主机敏感凭据在权限网关层无条件硬拦截；仓库内置 Kestrel 多租户靶场与不看口头报告、直读 SQLite 真值的 `native_score.py` 基准评测器。详见 [宿主机加固与 Kestrel 基准评测](/zh/docs/security-and-eval/)。
