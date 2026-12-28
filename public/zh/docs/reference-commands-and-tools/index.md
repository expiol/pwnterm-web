> Canonical HTML: https://pwnterm.sh/zh/docs/reference-commands-and-tools/ | Full index: https://pwnterm.sh/llms.txt

# 附录 B：CLI 子命令、斜杠面板与 83 个内置工具速查表

本章汇总 PwnTerm `v3.9.1` 根命令参数、全部 **26 个 CLI 子命令**与 **83 个内置 Agent 工具**（含常驻核心标记与渐进式加载规则）。交互式 `/slash` 面板速查见 [日常使用](/zh/docs/everyday-use/)。

## 根命令核心参数 (`pwnterm [flags] [prompt]`)

| 参数标志 | 功能说明 |
| --- | --- |
| `-m, --model <provider/model>` / `--provider <id>` | 指定模型（如 `deepseek/deepseek-chat`、`anthropic/claude-sonnet-4-20250514`、`ollama/qwen2.5-coder`）或服务商。 |
| `--base-url <url>` / `--api-key <key>` | 临时指定自定义兼容网关与 API Key。 |
| `--task <id>` / `--roe <file>` | 绑定评估任务（如 `PWN-1`）并加载 YAML/JSON 交战规则合约。 |
| `--proxy <url>` / `--proxy-llm` | 锁定全局工具断连熔断代理；`--proxy-llm` 将大模型 API 流量一并送入该代理。 |
| `--workflow <mode>` | 工作流姿态：`attack`（默认）\| `recon` \| `audit` \| `analysis` \| `report`。 |
| **`--readonly`** | **物理级只读会话**：从工具面与权限预检层彻底剥离 Shell、写文件、委派、C2、配置变更与主动网络探测（`--yes` 亦不可绕过）。 |
| **`--disallow-tools <names>`** | 逗号分隔禁用指定工具名或别名（物理移除 Schema 并硬拦截调用）。 |
| `-p, --print` / `--json` / `--resume <id\|last>` | 无头单次执行、输出纯净 JSON 事件流、从持久化安全检查点无损续跑。 |
| `-y, --yes` / `--max-turns <n>` / `--cwd <dir>` | 自动放行常规确认（**绝不**绕过 `tool_install`、`plugin_install`、代理扩权与 C2 真人 `[y/N]` 审批）；限制轮数；指定工作目录。 |

## 26 个 CLI 子命令全集

| # | 子命令 | 常用动作与参数 | 核心职责 |
| --- | --- | --- | --- |
| 1 | `pwnterm config` | `show`、`set`、`profiles`、`use <name>`、`delete-profile`、`path` | 管理多模型配置档、按角色模型分流（`roleProfiles`）、代理设置与脱敏配置查看。 |
| 2 | `pwnterm task` | `create`、`list`、`show <id>`、`scope` | 创建和管理 `PWN-1..N` 任务及授权范围。 |
| 3 | `pwnterm target` | `list`、`approve <host>`、`deny <host>` | 裁决通配符 Target Gate 新发现子域名（拒绝永久生效）。 |
| 4 | `pwnterm asset` | `list [--task PWN-1]` | 查看主机、开放端口、服务指纹与接口路由模板。 |
| 5 | `pwnterm finding` | `list [--task PWN-1]` | 分组查看 `verified` 真值漏洞与 `candidate` 候选线索。 |
| 6 | `pwnterm evidence` | `verify --task <id> --evidence <id> --result <confirmed\|contradicted>` | 操作员专属真值签发入口（`contradicted` 自动触发级联 `[Re-review required]`）。 |
| 7 | **`pwnterm review`** | `[findings.json] [--task <id>] [--json] [--exit-code]` | **离线对抗式质疑复核器**：零网络/零模型驳回伪证（退出码 `10`）或追索缺失证据（`20`）。 |
| 8 | **`pwnterm gate`** | `--task <id> --fail-on <sev> [--sarif <f>] [--require-verified]` | **CI/CD 安全门禁评估器**：支持 CVSS v3.1 / 严重度阈值阻断与 `SARIF 2.1.0` 输出。 |
| 9 | `pwnterm proof` | `export --finding <id> -o <f>`、`replay <f> --identities-file <i.json>` | 导出并重放支持 `request_mutator` 签名的免凭证证据胶囊（退出码 `0/10/20/30/40`）。 |
| 10 | `pwnterm report` | `generate [--template standard\|sarif\|hackerone\|bugcrowd]`、`bundle` | 生成标准/SARIF/漏洞赏金模板报告，以及含 HMAC 证据保管链的脱敏 ZIP 包。 |
| 11 | `pwnterm verify-bundle` | `<bundle.zip> [--json]` | 离线校验证据包全部文件 SHA-256、HMAC `chain-of-custody.jsonl` 与验证权威性。 |
| 12 | `pwnterm plugin` | `catalog`、`add`、`setup`、`secret`、`use`、`inspect`、`doctor`、`keygen`、`sign`、`pack`、`verify`、`task`、`render` | 管理 5 个内置插件、真实 C2 + `0600` 密钥仓、Ed25519 打包与任务授权。 |
| 13 | `pwnterm tools` | `builtin [--json]`、`list`、`search`、`show`、`install [--run]`、`uninstall`、`ai` | 列出 83 个内置工具，管理 40 个内置红队 CLI 工具适配器与安装配方。 |
| 14 | `pwnterm node` | `add --ssh <user@host:port>`、`list`、`relay`、`remove` | SSH 零端口纳管跳板机、配置默认 `via` 二跳中继或移除节点。 |
| 15 | `pwnterm drone` | `--stdio`、`--connect wss://... --tls-fingerprint sha256:... --token-stdin` | 启动零 API Key、零本地数据库的无状态边缘执行器。 |
| 16 | `pwnterm hub` | `--listen`、`--tls-auto`、`--admin-user`、`--admin-pass`、`--mint-runtime-token` | 启动自托管 TLS 1.3 多机看板、证据库与反向节点控制中心。 |
| 17 | `pwnterm daemon` | `--listen`、`--tls-auto`、`--token`、`--allow-cidr`、`--telegram-token` | 启动无头守护服务、Web 接口与单授权 Chat ID Telegram 控制器。 |
| 18 | `pwnterm approval` | `list`、`decide <id> --approve\|--deny` | 裁决非阻塞挂起的 L3 假设分支审批单（Web 端支持 `改参放行`）。 |
| 19 | `pwnterm steer` | `<task-id> <instruction...>` | 向运行中任务的 Steering Inbox 实时注入纠偏指令。 |
| 20 | `pwnterm runs` | `[--task <id>] [--limit 25] [--json]` | 查看持久化安全检查点运行记录与 CNY/USD 花费。 |
| 21 | `pwnterm resume` | `[<run-id> \| --last]` | 从安全检查点无损恢复中断运行。 |
| 22 | `pwnterm mcp` | `list`、`tools` | 查看通用 `mcp.json` 服务与工具列表。 |
| 23 | `pwnterm prompt` | `[aggressive \| relaxed \| guarded]` | 打印三档内置系统提示词模板全文。 |
| 24 | `pwnterm notify` | `add`、`list`、`remove` | 管理带签名校验的 Webhook 与飞书群通知。 |
| 25 | `pwnterm doctor` / `stats` | *(无)* | 执行环境/工具/沙箱健康体检（`doctor`）或打印工作区统计（`stats`）。 |
| 26 | `pwnterm backup` / `prune` / `update` / `version` / `completion` | `--output`、`--older-than 720h --yes` | `0600` 热备份、历史任务清理、SHA-256 自升级、版本查询与 Shell 补全（合计构成 26+ CLI 入口）。 |

## 83 个内置 Agent 工具分类速查 (`pwnterm tools builtin`)

默认会话初始仅挂载 **15 个常驻核心工具**（下表标 `★` 的 14 个工具 + 常驻元工具 `ToolSearch`；`recon` 模式进一步收缩至 7 个），其余专用原语均通过 `ToolSearch` 按需加载；任务授权的只读插件工具另按 `mcp__<plugin-id>__<tool>` 动态挂载。

| 分类 | 内置工具清单（合计 83 个，外加常驻加载器 `ToolSearch`） | 核心职责与安全边界 |
| --- | --- | --- |
| **1. 协议、竞态、变异、越权与 7 大验证器 (15)** | `http_request`、`raw_http_request`、`http_race_probe`、`request_mutator`、`ws_probe`、`oast_allocate`、`oast_poll`、`traffic_replay_matrix`、`id_flow_graph`、`run_oracle`、`traffic_search`、`WebFetch`★、`upsert_identity`、`list_identities`、`identity_session` | 全量强制过范围/RoE 网关：HTTP/1.1 原始帧、单连接 H2 多流单包（`h2_single_packet`）/ H1 末字节屏障竞态、沙箱 JS/Python 签名变异、WS/SSE 与 CSWSH 矩阵、OAST 盲打、浏览器会话同步与续期、资源 ID 越权图、FTS5 流量检索，以及 7 大确定性在线验证器。 |
| **2. 世界图、蒸馏、离线审计与证据账本 (25)** | `sync_recon`、`js_recon`、`openapi_diff`、`code_route_recon`、`vuln_intel`、`ad_triage`、`cloud_audit`、`bin_triage`、`insert_assets`、`list_assets`、`list_untested_assets`、`record_graph_edge`、`record_fact`、`memory_note`、`propose_hypothesis`、`update_hypothesis`、`list_hypotheses`、`attack_paths`、`report_finding`、`list_findings`、`record_evidence`、`record_retest`、`read_artifact_slice`、`manage_criteria`、`goal_met` | 6 类扫描器 + OpenAPI/GraphQL/gRPC 蒸馏（含 11 类 `ai:*` AI 服务指纹）、纯 Go 离线域控 ADCS/Kerberos 审计（`ad_triage`）、云 IAM/K8s/Terraform 审计（`cloud_audit`）、二进制保护位分析（`bin_triage`）、FIRST CVSS v3.1 候选上报与 `/cleanup` 留痕清理台账。 |
| **3. 持久终端、回调监听与受控 Chrome (12)** | `Bash`★、`session_open`、`session_send`、`session_read`、`session_resize`、`session_close`、`session_list`、`listener_open`、`listener_list`、`listener_close`、`browser`、`browser_agent` | 绑定任务回环代理令牌的 Shell 与常驻 PTY/`tmux` 会话（含 `session_attach_info`）、本地回调监听，以及零 MITM CDP HTTPS 流量自动入库的受控 Chrome 与浏览器子 Agent。 |
| **4. 配置、渐进安装与提问 (10)** | `configure_engagement`★、`configure_runtime`★、`add_task_scope`、`propose_roe`、`AskUserQuestion`★、`Skill`★、`tool_catalog`、`tool_install`（**真人 `[y/N]` 审批**）、`plugin_search`★、`plugin_install`（**真人 `[y/N]` 审批**） | 启动自动探活 40 个红队 CLI（`Catalog (* = on PATH)`）；缺工具或插件时仅主会话可经 `tool_install` / `plugin_install` 弹真人 `[y/N]` 审批卡安装。 |
| **5. 子 Agent、C2 与本地文件 (21)** | `Agent`★、`TaskList`、`TaskGet`、`TaskKill`、`search_worker_traces`、`TodoWrite`★、`EnterPlanMode`、`ExitPlanMode`；`c2_list_sessions`、`c2_list_listeners`、`c2_list_operations`、`c2_task_output`、`c2_task_execute`（**真人审批**）、`c2_task_stop`（**真人审批**）；`Read`★、`Write`★、`Edit`★、`MultiEdit`、`Glob`★、`Grep`★ | 独立上下文子任务与脱敏轨迹检索；`pwnterm-c2/1` 窄桥接（执行/停止逐次真人审批）；本地白盒检索与编辑（`~/.pwnterm` 全工具无条件禁入）。 |

## 版本演进速览 (`v2.0` → `v3.9.0`)

- **`v3.9.0`**：双层默认 **实战规范与 OPSEC 体系（`pwnterm-tradecraft`）**（任务态 WAF 先验感知与渐进式端口测绘、高仿真测试账号人格、默认不拖库最小证明与 `memory_note` `/cleanup` 清理台账）、**83 个内置工具**（新增纯 Go 离线审计 `ad_triage`、`cloud_audit`、`bin_triage`）与 **15 套 MIT `bughunt-*` 战术手册**（新增域控 ADCS/Kerberos、云 IAM、Linux 提权）、单连接 HTTP/2 多流单包竞态引擎（`h2_single_packet`）、FIRST CVSS v3.1 计算器 + `SARIF 2.1.0` / HackerOne / Bugcrowd 导出 + `pwnterm gate`（第 26 个子命令）、`/remote` Web 端 `改参放行`（`Edit & Allow`）与 CAS 截图媒体预览、运行时轮数耗尽无工具总结挽救（`ConcludeOnMaxTurns`）/ 角色模型分流（`RoleProfiles`）/ `[STALE SESSION]` 守卫 / 重复行折叠与控制 Token 无损消解 / 11 类 `ai:*` 资产指纹、HMAC 证据保管链（`chain-of-custody.jsonl`），以及 6 阶能力阶梯与 XBOW/CVE-Bench 评测适配器。
- **`v3.8.0`**：Codex 式混合存储重构（**Schema v22**：精简 21 张流式/切片/日志表至 32 张核心 SQLite 表，配合 `~/.pwnterm/engagements/<PWN-N>/` JSONL 哈希链轨迹与标准 asciinema v2 `<ses_id>.cast` 终端录像）、图原生证据包（`pwnterm.evidence/1`，读时由权威真值账本动态合成判定与收据）、4 分区攻击拓扑（`pwnterm.topology/1`），以及 Web 工作台交互式**攻击拓扑与证据链图谱 UI**（主域/RFC1918 网段边框、多跳因果高亮、真值收据抽屉与内置 `.cast` 终端回放器）。
- **`v3.7.0`**：80 个内置工具与三层按需生长（`Catalog (* = on PATH)` 探活 + 真人 `[y/N]` 审批 `tool_install`）；12 项原生攻防原语（`raw_http_request`、`http_race_probe`、`request_mutator`、`ws_probe`、`oast_*`、`js_recon`、`openapi_diff`、`code_route_recon`、`identity_session`、`id_flow_graph`、`vuln_intel`）；受控 Chrome 零 MITM CDP HTTPS 明文入库与 SQLite `Schema v21`（FTS5 `trigram` + CAS 冷分流）；新增 `bfla-write`、`oast-callback`、`boolean-diff`、`timing-diff`（共 7 大验证器）与胶囊变异器签名重放；物理级 `--readonly` / `--disallow-tools` 与 TSecBench v2。
- **`v3.6.0`**：离线对抗式质疑复核器 `pwnterm review`（零网络驳回伪证与追索缺失证据）、出口网关范围漂移检测（Scope-Drift Detection）与 TSecBench 跨轮次状态加固。
- **`v3.3.0` – `v3.5.1`**：不可变签名插件平台（`.pwnterm-plugin`、5 个内置第一方插件、真实 Caldera/Sliver `plugin setup` + `0600` `plugin-env` 密钥仓、`plugin_search` + 真人审批 `plugin_install`、`plugin doctor`）与第三方二进制强制 Seatbelt / `bubblewrap` 内核沙箱。
- **`v3.0.0` – `v3.2.0`**：服务端真值体系、Proof Capsule v1、11 套 MIT `bughunt-*` 手册、OpenAPI `接口×角色` 覆盖率与 `native_score.py`、无环假设 DAG、Target Gate、脱敏 `worker_traces`、任务级命名 `ProxyProfiles`，以及原生 Go CDP 受控浏览器工作台与 CNY 预算门禁。
- **`v2.0.0` – `v2.2.0`**：SQLite 攻防世界图与断点 `resume`、套接字范围网关与代理掉线熔断、`/remote` 控制台、免密钥 `hub`/`drone` 二跳集群与 Kestrel 基准靶场。
