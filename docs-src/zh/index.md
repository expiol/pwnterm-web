# 什么是 PwnTerm？

PwnTerm 是单二进制分发的开源终端红队与安全评估运行时（`v3.9.0`，MIT 许可）。它将 20+ 主流大模型约束在纯 Go 确定性安全引擎之上，默认仅常驻 15 个极简核心工具，按需生长出 83 个内置安全原语、15 套战术 Playbook + 默认 `pwnterm-tradecraft` 实战规范、40 个红队 CLI 适配器与 5 个签名扩展插件。

> [!IMPORTANT]
> 通用编程 Agent 直接做渗透测试存在四大硬伤：**压缩后丢资产与死路、代理断连回退直连漏真 IP、扫描器长输出刷爆上下文、把软 200 页面误报为高危漏洞**。PwnTerm 从 SQLite 图谱、套接字网关到 7 大在线验证器逐一在架构层根治。

## 18 篇文档导航

:::cards
- [快速开始] [安装与第一场评估任务](/zh/docs/install-and-first-task/) :: 5 分钟完成单二进制安装、代理与模型引导，跑通首场带真值验证的评估。
- [快速开始] [工作原理：四阶段闭环](/zh/docs/how-it-works/) :: 定界路由、探测蒸馏、真值核验、交付重放闭环，以及三层渐进式能力挂载。
- [核心架构] [系统架构与混合式攻防世界图](/zh/docs/architecture/) :: Go 模块分层、platform.db Schema v22 + `engagements/<PWN-N>/` 混合存储、4 分区攻击拓扑与抗损压缩回注。
- [核心架构] [授权规则 RoE、目标门禁与命名代理](/zh/docs/egress-and-proxies/) :: 套接字层边界拦截、范围漂移告警、Target Gate 与任务级多代理熔断。
- [核心架构] [服务端真值、7 大验证器与证据胶囊](/zh/docs/verification-and-proof/) :: 7 大实时在线验证器、pwnterm review 对抗复核、pwnterm gate 门禁与证据胶囊。
- [核心架构] [15 套战术 Playbook、默认实战规范与覆盖率](/zh/docs/playbooks-and-coverage/) :: 双层默认 OPSEC 实战红线、按需触发 15 类漏洞手册并追踪接口 × 角色覆盖率。
- [工作台与多机集群] [受控 Chrome 浏览器工作台](/zh/docs/browser-workbench/) :: 免 MITM 证书自动采集 HTTPS 明文入库、登录态同步、录屏回放与 Web 人工接管。
- [工作台与多机集群] [/remote 工作台与免密钥多机集群](/zh/docs/remote-and-fleet/) :: 零模型密钥下放统管公网 VPS 与 SSH 零端口内网跳板机，支持二跳穿透审计。
- [插件与系统沙箱] [插件平台架构与系统内核沙箱](/zh/docs/plugins-overview/) :: 5 个内置第一方集成、0600 密钥仓、真人 [y/N] 审批安装与 Seatbelt/bwrap 沙箱。
- [参考附录] [附录 A & B：配置、26 个子命令与 83 个工具](/zh/docs/reference-commands-and-tools/) :: ~/.pwnterm 字典、config.json 规范、26 个 CLI 子命令与 83 个内置工具速查。
:::

## 核心原语速查

| 原语 | 职责说明 | 入口 / 存储 |
| --- | --- | --- |
| **评估任务 (`PWN-N`)** | 隔离授权范围、RoE、代理白名单、多角色凭证、资产、漏洞与 CNY/USD 预算。 | `platform.db`、`/task`、`pwnterm task` |
| **攻防世界图 (`Schema v21`)** | 持久保存资产、身份、FTS5 `trigram` 流量、OAST、竞态/变异器、ID 流图与证据链。 | `~/.pwnterm/platform.db` (`0600`) |
| **三层渐进式工具架构** | 15 个常驻核心 → `ToolSearch` 按需挂载 68 个专用原语（合计 83 个） → 真人 `[y/N]` 审批 `tool_install` / `plugin_install`。 | `ToolSearch`、`pwnterm tools`、`/plugin` |
| **RoE、Target Gate 与代理熔断** | 版本化 RoE、通配符新主机审批、范围漂移告警与命名代理独立断连熔断。 | `/roe`、`/targets`、`/proxy` |
| **7 大验证器与对抗复核** | `bola-diff`、`bfla-write`、`unauth-exposure`、`auth-boundary`、`oast-callback`、`boolean-diff`、`timing-diff` 及 `pwnterm review`。 | `run_oracle`、`pwnterm review`、`pwnterm proof` |
| **免 MITM 受控浏览器** | 走范围网关的 Go CDP Chrome，直接抓取 HTTPS 明文报文与 `HttpOnly` 会话入库。 | `browser`、`identity_session`、`/remote` |

## 九大技术支柱 {#pillars}

### 01. 快速开始与对话式 CLI {#quickstart}

单命令完成 SHA-256 校验安装，输入 `pwnterm` 即可锁代理、选模型并用自然语言启动测试；支持 `--readonly` 与 `--disallow-tools` 物理只读边界。详见 [安装与第一场评估任务](/zh/docs/install-and-first-task/) 与 [日常使用](/zh/docs/everyday-use/)。

### 02. 攻防世界图与上下文压缩 {#architecture}

`~/.pwnterm/platform.db`（WAL SQLite `v21`）内置 FTS5 全文流量检索与 CAS 二进制冷分流；扫描器输出自动蒸馏入图，`/compact` 从数据库回注确定性任务快照。详见 [系统总体架构](/zh/docs/architecture/)。

### 03. 范围门禁与命名代理路由 {#egress}

全部 HTTP/原始帧/竞态/WS 探针、`Bash`、PTY 与 Chrome 均经 `internal/egress` 出网，内置防重绑定校验、Target Gate、范围漂移检测与命名代理熔断。详见 [授权规则与命名代理](/zh/docs/egress-and-proxies/)。

### 04. 真值体系、7 大验证器与证据胶囊 {#verification}

`report_finding` 默认仅记为 `candidate`；须经 7 大实时验证器或操作员签发收据才晋升 `verified`，配合离线 `pwnterm review` 质疑复核与支持 `request_mutator` 签名重放的 `Proof Capsule`。详见 [真值验证与证据胶囊](/zh/docs/verification-and-proof/)。

### 05. 战术 Playbook 与覆盖率矩阵 {#playbooks}

内置双层默认 OPSEC 实战规范（任务态常驻红线 + `pwnterm-tradecraft`）与 15 套按需加载的 MIT 漏洞狩猎 Playbook（闲置开销 ≤500 tokens），支持 OpenAPI/GraphQL/gRPC 与多框架源码路由导入并追踪 `(接口 × 角色)` 覆盖率。详见 [战术 Playbook 与覆盖率](/zh/docs/playbooks-and-coverage/)。

### 06. 受控浏览器工作台 {#browser-fleet}

受控 Chrome 无需配置自签 CA 即可通过 CDP 自动采集范围内 HTTPS 明文报文入库，支持持久化 Profile、`identity_session` 会话同步、300 帧录屏与 Web 5 分钟人工接管。详见 [受控浏览器工作台](/zh/docs/browser-workbench/)。

### 07. 免密钥分布式多机集群 {#fleet}

默认零监听端口；按需开启 `/remote` 或 `pwnterm hub`，通过 SSH 零端口 `--stdio` 或 TLS 1.3 指纹锁定调度无状态 `pwnterm drone` 跳板机（支持 `node` + `via` 二跳穿透审计）。详见 [Web 工作台与多机集群](/zh/docs/remote-and-fleet/) 与 [假设调度与子 Agent](/zh/docs/orchestration-and-subagents/)。

### 08. 真实 C2、MCP 与沙箱插件 {#plugins}

内置 5 个第一方插件（`c2-caldera`、`c2-sliver`、`mcp-cve-kb`、战术包与报告包），支持 `0600` 密钥仓、Agent `plugin_search` + 真人 `[y/N]` 审批 `plugin_install`，第三方二进制强制隔离于 Seatbelt / `bubblewrap` 沙箱。详见 [插件平台总览](/zh/docs/plugins-overview/)、[开发插件](/zh/docs/plugins-authoring/) 与 [OS 内核沙箱](/zh/docs/os-sandbox/)。

### 09. 不可信目标隔离与基准评测 {#security}

目标回包自动剥离危险控制序列并施加污点围栏，`~/.pwnterm` 在权限网关无条件封锁；内置 Kestrel 原生 SQLite 真值评分器与 TSecBench v2 动态竞赛评测。详见 [安全加固与基准评测](/zh/docs/security-and-eval/) 与 [配置路径附录](/zh/docs/reference-paths-and-config/)。
