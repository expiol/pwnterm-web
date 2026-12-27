> Canonical HTML: https://pwnterm.sh/zh/docs/architecture/ | Full index: https://pwnterm.sh/llms.txt

# 系统总体架构与 SQLite 攻防世界图

PwnTerm 采用纯 Go（`1.26+`，`CGO_ENABLED=0`）模块化单二进制架构。同一可执行文件同时承担本地交互 TUI（`pwnterm`）、无头引擎（`pwnterm -p`）、控制中心（`daemon` / `hub`）、无状态边缘节点（`drone`）与只读插件子进程入口（`__plugin-adapter`）。

## 核心子系统职责

| 子系统层级 | 核心职责 |
| --- | --- |
| **交互与回合引擎** (`cli`, `query`, `prompt`) | 流式 TUI、斜杠面板、`[y/N/a]` 审批卡；三档提示词姿态自动匹配、CNY/USD 成本硬门禁、断点检查点与 `/compact` 状态回注压缩。 |
| **渐进式工具与编排** (`tools`, `catalog`, `orchestrator`) | 80 个内置原语（15 常驻 + `ToolSearch` 按需挂载）、40 个红队 CLI 探活与 `tool_install`、11 套战术 Playbook 及无环假设 DAG 调度器。 |
| **套接字出口网关** (`egress`, `browser`) | 版本化 RoE、通配符 Target Gate、范围漂移检测、命名代理熔断，以及零 MITM HTTPS 流量自动入库的受控 Chrome 引擎。 |
| **真值核验与世界图** (`verify`, `platform`, `sanitize`) | WAL SQLite 攻防世界图（`Schema v21`）、扫描与规范蒸馏器、7 大在线验证器、`pwnterm review` 对抗复核、证据胶囊与 ANSI/污点隔离。 |
| **插件沙箱与多机集群** (`plugin`, `sandbox`, `daemon`, `fleet`) | Ed25519 签名插件、`0600` 密钥仓、只读 MCP、`pwnterm-c2/1` 桥接、Seatbelt/`bubblewrap` 内核沙箱，以及免密钥 `hub`/`drone` 集群。 |

## `~/.pwnterm` 统一存储与权限网关硬隔离

所有持久化状态统一收纳于 `~/.pwnterm`（可通过 `PWNTERM_HOME` 覆盖，目录 `0700`、敏感文件 `0600`）。

> [!IMPORTANT]
> 整个 `~/.pwnterm` 目录树在权限网关层受**无条件硬封锁**（不依赖污点标记）：无论是主会话、自主调度器还是子 Agent，`Read`、`Glob`、`Grep`、`Write`、`Edit`、`MultiEdit`、`Bash`、`session_open` 与 `session_send`（含参数、工作目录、标准输入与软链接真实路径）一旦触碰 `~/.pwnterm` 立即拒绝，防止提示注入窃取 `config.json`、`platform.db` 或插件私钥。

## SQLite 攻防世界图 (`platform.db`，Schema v21)

`platform.db` 运行于 WAL 并发模式（`0600`），通过六大表族持久化整场评估记忆：

| 表族 | 核心数据表（Schema v21） | 存储内容 |
| --- | --- | --- |
| **任务与边界策略** | `tasks`、`roe_versions`、`target_approvals`、`task_criteria` | 任务范围、带 SHA-256 的不可变 RoE 版本链、Target Gate 审批状态、任务代理白名单、插件授权与验收判据。 |
| **资产、对象图与情报** | `assets`、`identities`、`resource_objects`、`vuln_advisories`、`graph_edges`、`facts` | 主机/端口/接口模板、多角色凭证、被动提取的跨角色 JSON 资源 ID 流图、离线 SemVer 漏洞库、拓扑关系边与已溯源事实。 |
| **全文流量、冷分流与探针** | `traffic`、`traffic_fts`、`artifacts`、`oast_*`、`request_mutators`、`race_probe_runs` | 带 `identity_role`/`proxy_profile`/`source` 的报文记录、FTS5 `trigram` 子串全文索引、CAS 二进制大载荷冷分流、OAST 盲打记录、签名变异器与并发竞态账本。 |
| **假设 DAG 与轨迹** | `hypotheses`、`agent_runs`、`run_events`、`worker_traces` | 带 `depends_on_json` 的无环假设图、含 CNY/USD 累计的断点日志，以及预擦除密钥的并行 Worker 轨迹摘要（每任务滚动保留 2,000 条）。 |
| **真值账本与复测** | `findings`、`evidence`、`evidence_links`、`evidence_verifications`、`retests` | `candidate` vs `verified` 漏洞、`TrustAgent` vs `TrustTarget` 证据分级、`operator` / `oracle:*:v1` 验证收据与胶囊回归记录。 |
| **多机集群与 C2 审计** | `nodes`、`relay_audit`、`c2_actions`、`activities` | 边缘节点注册表、二跳穿透双端审计记录，以及幂等 `pwnterm-c2/1` 动作状态机。 |

## 扫描蒸馏器、CAS 冷分流与 `/compact` 抗损压缩

- **扫描器与接口规范蒸馏**：执行 `subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei` 或通过 `sync_recon` 导入 OpenAPI 3 / Swagger 2 / GraphQL / gRPC 时，原始长输出与超限二进制响应体自动按 SHA-256 存入内容寻址（CAS）冷存储文件；结构化资产去重写入 `assets`，仅向模型回传精简增量与 `read_artifact_slice` 切片句柄。
- **`/compact` 数据库真值回注**：当上下文接近 `ContextWindow - ContextReserveTokens`（或手动 `/compact`）时，引擎完整保留尾部活跃交互（`KeepRecentTokens`）、折叠早期历史，并**直接从 `platform.db` 实时查询拼装确定性任务快照**（当前范围/RoE/代理状态、角色名与活跃 PTY/浏览器/OAST 句柄、已确认真值 vs 候选 vs 门禁反证、已证伪死路及未测覆盖率缺口），彻底消除自由文本摘要导致的失忆退化。
