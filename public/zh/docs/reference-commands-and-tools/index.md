> Canonical HTML: https://pwnterm.sh/zh/docs/reference-commands-and-tools/ | Full index: https://pwnterm.sh/llms.txt

# 附录 B：CLI 子命令、斜杠面板与 67 个内置工具速查表

本章提供 PwnTerm `v3.5.1` 全量命令行参数、24 个 CLI 子命令与 67 个内置 Agent 工具的一站式检索表。

## 根命令全局参数 (`pwnterm [flags] [prompt]`)

| 参数标志 | 功能说明 |
| --- | --- |
| `-m, --model <provider/model>` | 指定模型或 `服务商/模型`（如 `deepseek/deepseek-chat`、`anthropic/claude-sonnet-4-20250514`、`ollama/qwen2.5-coder`）。 |
| `--provider <id>` | 指定服务商目录 ID（`deepseek`、`anthropic`、`openai`、`gemini`、`openrouter`、`ollama` 等）。 |
| `--base-url <url>` / `--api-key <key>` | 临时覆盖自定义 OpenAI 兼容网关地址与 API Key。 |
| `--context-window <tokens>` | 手动覆盖上下文窗口大小（如 `300k`、`1m`；默认 `0` 自动按模型元数据识别）。 |
| `--task <id>` | 启动时直接绑定到指定评估任务（如 `PWN-1` 或 `tsk_...`）。 |
| `--roe <file>` | 加载并强制执行指定的交战规则文件（YAML 或 JSON）。 |
| `--proxy <url>` | 强制锁定全局工具出口代理（如 `socks5://127.0.0.1:1080`，启用掉线即锁死熔断）。 |
| `--proxy-llm` | 将大模型 API 推理流量也一并路由通过 `--proxy`。 |
| `--workflow <mode>` | 指定工作流模式：`attack`（默认）\| `recon` \| `audit` \| `analysis` \| `report`。 |
| `-p, --print` | 非交互无头单次运行模式。 |
| `--json` | 输出机器可读的 JSON 事件流（自动静默一切 UI 装饰与更新提示）。 |
| `--resume <run-id\|last>` | 从最近一次持久化安全检查点无损恢复中断的运行。 |
| `--max-turns <n>` | 可选限制单次提示词最大推理轮数（默认 `0` 不限）。 |
| `-y, --yes` | 自动放行常规工具确认（**绝不**自动放宽插件白名单、代理白名单或 `c2_task_execute` 真人审批单）。 |
| `--cwd <dir>` / `-v, --verbose` / `-d, --debug` | 指定工作目录、展示详细工具耗时与调试诊断输出。 |

## 24 个 CLI 子命令全集

| 子命令 | 常用动作与关键参数 | 核心职责 |
| --- | --- | --- |
| `pwnterm config` | `show`、`set`、`profiles`、`use <name>`、`delete-profile`、`path` | 管理多套模型配置档、持久化代理开关与查看脱敏生效配置。 |
| `pwnterm task` | `create`、`list`、`show <id>`、`scope` | 创建、查看评估任务（`PWN-1..N`）并增改授权测试范围。 |
| `pwnterm target` | `list`、`approve <host>`、`deny <host>` | 操作员专属通配符新目标门禁（Target Gate）审批与永久拉黑。 |
| `pwnterm asset` | `list [--task PWN-1]` | 查看任务已发现的主机、开放端口、服务与 OpenAPI 接口模板。 |
| `pwnterm finding` | `list [--task PWN-1]` | 查看已通过验证器确认的真值漏洞与未验证候选列表。 |
| `pwnterm evidence` | `verify --task <id> --evidence <id> --result <confirmed\|contradicted>` | 操作员专属证据真值签发入口（写入 `verified_by=operator` 权威记录）。 |
| `pwnterm proof` | `export --finding <id> -o <file>`、`replay <file> --identities-file <f>` | 导出并重放零凭证 `pwnterm.proof-capsule/1` 证据胶囊（退出码 `0`/`10`/`20`/`30`/`40`）。 |
| `pwnterm report` | `generate [--template standard\|executive\|technical]`、`bundle`、`findings-csv` | 生成 Markdown/HTML 三档模板报告、脱敏证据 ZIP 包或漏洞 CSV。 |
| `pwnterm verify-bundle` | `<bundle.zip> [--json]` | 离线核验导出证据包内全部文件的 SHA-256 及 `finding_verification.json` 真值权威性。 |
| `pwnterm plugin` | `catalog`、`add`、`setup c2-caldera\|c2-sliver`、`secret set\|clear\|list`、`use`、`inspect`、`doctor`、`install`、`enable`、`disable`、`remove`、`list`、`show`、`verify`、`hash`、`keygen`、`sign`、`pack`、`task [allow\|deny\|list\|restrict]`、`render`、`help` | 真实插件目录/C2 配置 + 0600 密钥仓、Ed25519 `.pwnterm-plugin` 打包、任务级授权与报告包渲染。 |
| `pwnterm node` | `add --ssh <user@host:port>`、`list`、`relay`、`remove` | 通过 SSH 零端口纳管边缘跳板机、设置默认 `via` 中继跳板或吊销节点。 |
| `pwnterm drone` | `--stdio`、`--connect wss://... --tls-fingerprint sha256:... --token-stdin` | 启动零大模型密钥、零数据库的无状态边缘执行节点。 |
| `pwnterm hub` | `--listen`、`--tls-auto`、`--admin-user`、`--admin-pass`、`--mint-runtime-token` | 启动自托管多机任务看板、资产/证据库与反向 TLS 1.3 控制中心。 |
| `pwnterm daemon` | `--listen`、`--tls-auto`、`--token`、`--allow-cidr`、`--telegram-token` | 启动无头自主评估守护服务、Web 工作台接口与 Telegram 控制器。 |
| `pwnterm approval` | `list`、`decide <id> --approve\|--deny` | 查看并裁决非阻塞挂起的 L3 高危假设分支审批单。 |
| `pwnterm steer` | `<task-id> <instruction...>` | 向运行中任务的 Steering Inbox 实时推入方向纠偏指令。 |
| `pwnterm runs` | `[--task <id>] [--limit 25] [--json]` | 列出持久化安全检查点运行记录与累计费用。 |
| `pwnterm resume` | `[<run-id> \| --last]` | 从断点安全恢复中断的运行（绝不重复执行带副作用的工具调用）。 |
| `pwnterm tools` | `builtin`、`list`、`search`、`show`、`install`、`uninstall`、`ai` | 查看 67 个内置工具清单，管理外部安全工具适配器技能文档。 |
| `pwnterm mcp` | `list`、`tools` | 查看操作员通用 `mcp.json` 服务与连通工具列表。 |
| `pwnterm prompt` | `[aggressive \| relaxed \| guarded]` | 查看三档内置系统提示词模板全文。 |
| `pwnterm notify` | `add`、`list`、`remove` | 管理带签名校验的 Webhook 与飞书群告警通知通道。 |
| `pwnterm stats` / `doctor` | *(无)* | 打印工作区统计摘要，或执行全量环境与沙箱健康体检。 |
| `pwnterm backup` / `prune` / `update` / `version` / `completion` | `--output`、`--older-than 720h --yes` | `0600` 数据库热备份、干跑优先的历史任务清理、SHA-256 在线自升级与 Shell 自动补全脚本生成。 |

## 67 个内置 Agent 工具分类速查 (`pwnterm tools builtin`)

除以下 67 个编译在二进制内的原生工具外，经任务授权的只读 MCP 插件工具会按 `mcp__<plugin-id>__<tool>` 动态挂载。

### 1. HTTP 探测、多身份越权矩阵与在线真值验证器（7 个）

| 工具名称 | 属性标签 | 功能职责 |
| --- | --- | --- |
| `http_request` | `范围网关`、`proxy_profile`、`node`/`via` | 走范围网关的 HTTP/HTTPS 客户端，自动记录 `identity_role` 归属并逐跳复检重定向。 |
| `traffic_replay_matrix` | `范围网关`、`proxy_profile` | 单次调用跨多个已登记身份 + `unauth` 并发回放同一请求，输出状态码/字节数/差异对比表。 |
| `run_oracle` | `范围网关`、`确定性真值` | 在线运行 `bola-diff`、`unauth-exposure` 或 `auth-boundary` 验证器（含 `nc-<16hex>` 随机负对照）并签发可信收据。 |
| `traffic_search` | `只读`、`并发安全` | 按主机、路径、状态码、角色名或报文头/正文关键词检索历史捕获流量。 |
| `WebFetch` | `只读`、`并发安全`、`proxy_profile` | 受范围网关保护的网页/文档抓取与净文本提取工具。 |
| `upsert_identity` / `list_identities` | `list` 为 `只读` | 新增/更新测试角色认证头与 Cookie（`list_identities` 自动遮蔽密文值）。 |

### 2. 攻防世界图、扫描蒸馏、假设图与证据账本（18 个）

| 工具名称 | 属性标签 | 功能职责 |
| --- | --- | --- |
| `sync_recon` | `蒸馏器` | 将 `subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei` 输出或 `openapi_json` 蒸馏入 `assets` 并冷归档原始输出。 |
| `insert_assets` / `list_assets` / `list_untested_assets` | `list_*` 为 `只读` | 写入结构化资产，或查询现有资产及尚未测试的 `接口 × 角色` 覆盖率缺口。 |
| `record_graph_edge` / `record_fact` / `memory_note` | `持久化记忆` | 写入拓扑关系边、关键事实与跨 `/compact` 持久保留的备忘笔记。 |
| `propose_hypothesis` / `update_hypothesis` / `list_hypotheses` | `DAG 编排` | 构建带 `depends_on` 前置依赖的无环假设节点并更新验证结论。 |
| `attack_paths` | `只读`、`并发安全` | 实时聚合多跳攻击路径并计算 `EvidenceGrade`（`evidence_backed` vs `possible`）。 |
| `report_finding` / `list_findings` | `默认 candidate` | 上报候选漏洞线索（模型无法直接写 `verified`）或检索任务漏洞清单。 |
| `record_evidence` / `record_retest` / `read_artifact_slice` | `read_*` 为 `只读` | 绑定网关真实报文/产物（`TrustTarget`）或备注（`TrustAgent`）、记录复测结果、按偏移切片翻阅冷归档大文件。 |
| `manage_criteria` / `goal_met` | `任务验收` | 维护任务完成判据并在全部真值目标达成时宣告收官。 |

### 3. 持久终端、回调监听与受控 Chrome 浏览器（12 个）

| 工具名称 | 属性标签 | 功能职责 |
| --- | --- | --- |
| `Bash` | `变更型`、`proxy_profile`、`node`/`via` | 执行 Shell 命令（自动注入任务绑定的回环代理令牌并拦截对 `~/.pwnterm` 的一切访问）。 |
| `session_open` / `session_send` / `session_read` / `session_resize` / `session_close` / `session_list` / `session_attach_info` | 持久 PTY / `tmux` | 跨轮次常驻交互式 Shell、SSH 会话、数据库客户端与交互式调试终端。 |
| `listener_open` / `listener_list` / `listener_close` | 回调监听 | 受控带外（OOB）回调与交互监听管理。 |
| `browser` / `browser_agent` | `范围网关`、`proxy_profile`、`node`/`via` | 原生 Go CDP 受控 Chrome 浏览器（25+ 动作、持久化配置、`HttpOnly` Cookie、HAR、Web 接管）及高层浏览器子 Agent。 |

### 4. 评估策略、子 Agent 编排、C2 桥接、插件审批与本地文件（30 个）

| 分组 | 工具清单 | 关键边界说明 |
| --- | --- | --- |
| **任务与运行时自配置 (4)** | `configure_engagement`、`configure_runtime`、`add_task_scope`、`propose_roe` | 支撑 `pwnterm-settings` 自然语言配置；放宽安全策略始终要求交互终端真人确认。 |
| **子 Agent 与并行轨迹 (8)** | `Agent`、`TaskList`、`TaskGet`、`TaskKill`、`search_worker_traces`、`TodoWrite`、`EnterPlanMode`、`ExitPlanMode` | 独立上下文子任务委派、后台作业管控、跨 Worker 脱敏轨迹搜索与只读规划模式。 |
| **渐进发现与交互澄清 (3)** | `Skill`、`tool_catalog`（只读）、`AskUserQuestion`（只读） | 按需加载 `bughunt-*` / `plugin:*` 战术手册、只读检索工具目录、向操作员发起结构化提问（另有引擎自动按需挂载的 `ToolSearch`）。 |
| **插件发现与审批安装 (2)** | `plugin_search`（只读、常驻、主/子 Agent）；`plugin_install`（**逐次实时操作员审批**，仅主 Agent，`ToolSearch` 按需发现） | Agent 可搜索真实 bundled 插件并提议安装；每次安装要求操作员现场输入 `y`（`--yes`/bypass/非交互/子 Agent/plan 全拒）；模型永远不能提供密钥。 |
| **`pwnterm-c2/1` 窄桥接 (6)** | `c2_list_sessions`、`c2_list_listeners`、`c2_list_operations`、`c2_task_output`（只读）；`c2_task_execute`、`c2_task_stop`（**逐次真人审批**） | 仅当已签名的 `c2-adapter` 插件被启用并显式授权给当前任务时才可用。 |
| **本地文件与代码检索 (7)** | `Read`、`Glob`、`Grep`（只读、并发安全）；`Write`、`Edit`、`MultiEdit`（变更型） | 辅助白盒代码审计与报告编辑（`~/.pwnterm` 与宿主机敏感凭据目录无条件硬封锁）。 |

## 版本演进里程碑 (`v2.0` → `v3.5.1`)

- **`v3.5.1`**：真实插件 UX（撤掉 demo 主线）— bundled catalog/add/setup 配置真实 C2（Caldera/Sliver），endpoint 校验与本地密钥签名；0600 `plugin-env` 操作员密钥仓（隐藏输入、只存声明的 env refs、绝不记录）；`plugin secret`、`inspect`/`doctor` 就绪诊断；Agent `plugin_search` + 逐次操作员审批的 `plugin_install`（一次性 ticket、RoE/taint、模型不接触密钥）；内部 test adapter 不再面向用户。
- **`v3.5.0`**：一步式 `plugin use [--dry-run]`、内置 Ed25519 `keygen`/`sign`/`pack`（`.pwnterm-plugin` 单文件包）、`plugin inspect` & `doctor` 体检及 TUI `/plugin` 补全。
- **`v3.4.0`**：第三方二进制插件强制 OS 内核级沙箱隔离（macOS Seatbelt `sandbox-exec` + Linux `bubblewrap` `bwrap`）。
- **`v3.3.0`**：不可变插件注册表（`pwnterm-plugin.json` v1、`plugin-lock.json`）、只读 MCP 插件启动器（`mcp__<id>__<tool>`）、`pwnterm-c2/1` NDJSON 桥接器（Caldera、Sliver、Mock）与遵循代理策略的 `/update`。
- **`v3.2.0`**：服务端真值体系（`candidate` vs `verified` vs `control`）、三大实时 HTTP 验证器、免凭证 Proof Capsule v1、11 套 MIT `bughunt-*` 战术手册、OpenAPI `接口×角色` 覆盖率矩阵与 `native_score.py`、无环假设 `depends_on` DAG、通配符 Target Gate、脱敏 `worker_traces`、三档报告预设以及任务级命名代理 `ProxyProfiles`。
- **`v3.0.0` – `v3.1.0`**：原生 Go CDP 受控浏览器（`browser` & `browser_agent`）、命名持久化配置、`HttpOnly` Cookie 与多标签控制、Web 端 5 分钟人工接管租约、坐标批注、500 事件时间线、本地 300 帧录屏回放器、远端 Drone 浏览器动作对齐与 `TrafficBuffer` 流量回传，以及原生人民币（CNY）任务预算上限。
- **`v2.0.0` – `v2.2.0`**：SQLite 攻防世界图与断点 `resume`、套接字级范围网关与代理掉线熔断、`/remote` Web 工作台、免密钥 `pwnterm drone` / `hub` 多跳板集群（`node` + `via` + `relay_audit`）以及 Kestrel 对照基准靶场。
