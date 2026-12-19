> Canonical HTML: https://pwnterm.sh/zh/docs/architecture/ | Full index: https://pwnterm.sh/llms.txt

# 系统总体架构与 SQLite 攻防世界图

PwnTerm 采用 Go（`1.26+`，`CGO_ENABLED=0`）模块化单体架构构建。同一个静态二进制既可作为本地交互式终端（`pwnterm`）、无头批处理引擎（`pwnterm -p`）、可视化控制面（`pwnterm daemon` / `pwnterm hub`），也可作为无状态边缘执行节点（`pwnterm drone`）与内置只读插件子进程入口（`pwnterm __plugin-adapter`）。

## Go 核心子系统分层

```text
cmd/pwnterm/                 命令行总入口：TUI、config、task、target、proof、plugin、node、hub、drone
├── internal/cli/            终端流式 UI、斜杠命令补全菜单、首次引导与 [y/N/a] 审批卡片
├── internal/query/          模型回合引擎、工具调度、CNY/USD 成本门禁、/compact 状态回注压缩
├── internal/orchestrator/   无环假设 DAG 调度器、非阻塞 L3 分支审批与并行分支 Worker
├── internal/prompt/         按厂商自动匹配的提示词模板 (aggressive/relaxed/guarded) 与态势拼装
├── internal/tools/          65 个内置 Agent 工具 + 11 套按触发条件加载的 MIT 漏洞狩猎 Playbook
├── internal/verify/         纯 Go 在线真值验证器 (bola-diff / unauth-exposure / auth-boundary) 与证据胶囊
├── internal/egress/         套接字级范围/RoE 网关、通配符 Target Gate 与 v3.2 命名代理路由器
├── internal/browser/        原生 Go CDP Chrome 受控浏览器、300 帧录屏环、人工接管租约与远端协同中心
├── internal/plugin/         v3.3–v3.5 不可变插件仓库、Ed25519 单文件包、只读 MCP 与 pwnterm-c2/1 代理
├── internal/sandbox/        OS 内核级强制沙箱：macOS Seatbelt (sandbox-exec) 与 Linux bubblewrap (bwrap)
├── internal/daemon/ & fleet/ Web 工作台 API、CSRF/TLS 1.3 守卫、SSH 零端口托管与边缘 Drone RPC
├── internal/platform/       纯 Go WAL SQLite 攻防世界图 (Schema v19)、扫描蒸馏器、真值账本与报告引擎
├── internal/sanitize/       ANSI/OSC 终端转义剥离器、凭据脱敏器与不可信目标污点围栏
└── internal/storage/        统一收拢于 ~/.pwnterm (PWNTERM_HOME) 的 0600/0700 文件系统布局
```

## 统一运行态存储与权限硬隔离 (`~/.pwnterm`)

与在每个项目目录塞满隐藏文件夹的编程工具不同，PwnTerm 将所有持久化状态统一收纳在单一主目录下（默认 `~/.pwnterm`，可通过 `PWNTERM_HOME` 覆盖）。

> [!IMPORTANT]
> 整个 `~/.pwnterm` 目录树在权限网关层受到**无条件硬保护**（不依赖污点追踪）：无论是交互会话还是后台调度器/子 Agent，`Read`、`Glob`、`Grep`、`Write`、`Edit`、`MultiEdit`、`Bash`、`session_open` 与 `session_send`（含命令参数、工作目录、标准输入与软链接真实路径解析）一旦触碰 `~/.pwnterm` 即被直接拒绝，彻底杜绝目标通过提示注入诱导读取 `config.json`、`platform.db` 或签名私钥。

## SQLite 攻防世界图 (`platform.db`，Schema v19)

`platform.db` 运行在纯 Go SQLite 的 `WAL`（预写式日志）并发模式下，文件权限强制 `0600`，同时支撑前台 TUI、并行子 Agent 与 `/remote` 网页控制台的高并发读写。

### 六大核心数据表族

| 表族分类 | 代表数据表（演进至 Migration v19） | 核心职责 |
| --- | --- | --- |
| **任务与边界策略** | `tasks`、`roe_versions`、`target_approvals`、`task_criteria` | 存储任务授权范围、带版本与 SHA-256 的不可变 RoE 合约、通配符新主机审批状态（`pending`/`approved`/`denied`）、任务级代理白名单、插件授权列表（`allowed_plugins` + `task_restricted`）及验收目标。 |
| **攻击面与关系图谱** | `assets`、`identities`、`graph_edges`、`facts` | 存活主机、开放端口、服务指纹、OpenAPI 路由模板；命名测试身份（`admin`、`user_b`）；以及有向图边（`exposes`、`authenticates_to`、`pivots_to`）。 |
| **流量与冷归档产物** | `traffic`、`artifacts` | 自动关联 `identity_role`（请求角色）、`proxy_profile`（出口代理 ID）与 `source`（如 `http_request`、`oracle`、`browser`、`remote_browser`）的报文记录及冷存储 SHA-256 文件索引。 |
| **假设推理与轨迹** | `hypotheses`、`agent_runs`、`run_events`、`worker_traces` | 带不可变 `depends_on_json` 无环依赖图的攻击假设；含 CNY/USD 精确成本累计的断点恢复日志；以及预先剥离密钥的子 Agent 工具轨迹摘要（每任务保留最新 2,000 条）。 |
| **真值、门禁与复测** | `findings`、`evidence`、`evidence_links`、`evidence_verifications`、`retests` | 严格区分 `candidate` 候选与 `verified` 正式漏洞、`TrustAgent` 与 `TrustTarget` 证据来源、`operator` / `oracle:*:v1` 验证收据、`control_verified` 门禁反证与胶囊回归记录。 |
| **多机集群与 C2 审计** | `nodes`、`relay_audit`、`c2_actions`、`activities` | 已注册边缘节点、`pwn_rt_` 令牌哈希、跨节点二跳穿透预检/双端审计记录，以及幂等 `pwnterm-c2/1` 动作状态机（`pending` → `accepted` → `completed`/`stopped`/`failed`/`unknown_crash`）。 |

### 核心实体关联拓扑

```text
  tasks (PWN-1)
   ├──< roe_versions (不可变版本号 + SHA-256 哈希)
   ├──< target_approvals (通配符新主机门禁: pending | approved | denied)
   ├──< identities (角色名 -> 请求头/Cookie; 导出证据包自动脱敏值)
   ├──< assets (主机 / 端口 / 服务 / OpenAPI 接口模板)
   │     └──< traffic (报文对 + identity_role + proxy_profile)
   ├──< hypotheses (depends_on_json 无环前置依赖图)
   │     └──< worker_traces (脱敏后的并行子 Agent / Worker 工具摘要)
   └──< findings (默认仅创建为 candidate 候选)
         └──< evidence_links (supports | reproduces | contradicts)
               └──> evidence (TrustAgent | TrustTarget)
                     └──< evidence_verifications (operator | oracle:*:v1 权威收据)
```

## 扫描器输出蒸馏器与内容寻址冷存储

在普通 CLI Agent 里直接运行一次端口扫描或目录枚举，动辄产生数万行输出瞬间塞满上下文窗口。PwnTerm 内置了面向 `subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei` 与 OpenAPI 的结构化蒸馏管线：

1. **原始输出冷归档**：完整原始输出按内容 SHA-256 一次性落盘为任务 `artifact`，完全不进入对话历史。
2. **强类型资产入图**：解析器提取存活子域、端口服务、状态码、Web 指纹与接口定义，去重合并进 `assets` 表（遇到通配符新主机自动登记到 `target_approvals`）。
3. **高信噪比增量回传**：返回给大模型的仅是精简增量统计（新增了哪些主机/接口）以及可供 `read_artifact_slice` 按行或字节区间精确翻阅的产物 ID。

## `/compact` 抗损上下文压缩原理

当长周期评估接近 `ContextWindow - ContextReserveTokens`（或手动执行 `/compact`）时：

```text
压缩前：
  [系统提示词] + [180 轮探测请求、终端日志与推理历史]          ──► ~260k tokens

抗损压缩管线：
  1. 完整保留尾部最新活跃交互窗口 (`KeepRecentTokens`)，确保当前工具链不断裂；
  2. 折叠早期冗余对话文本，剔除已失效的中间探针噪声；
  3. 实时查询 `platform.db` 生成确定性【任务状态回注快照】：
     • 当前绑定任务、允许/禁测范围、RoE 哈希与锁定的代理配置状态
     • 已登记的角色身份名列表，以及仍在线的 PTY / 受控浏览器 / 监听器句柄
     • 已确认漏洞 (Verified) vs 待复核候选 (Candidate) vs 已验证安全门禁 (Controls)
     • 已证伪死路 (Falsified Hypotheses) 与尚未覆盖的接口×角色重点缺口
  4. 将结构化数据库真值快照 + 最新交互尾部重新拼装             ──► ~24k tokens
```

由于回注快照直接取自 **关系型 SQLite 真值表** 而非仅靠大模型自由文本总结，压缩后绝不会出现“忘掉禁测路径、丢失活跃 Shell 句柄、把已经排除的死路重新盲扫一遍”的失忆退化。
