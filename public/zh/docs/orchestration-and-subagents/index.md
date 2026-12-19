> Canonical HTML: https://pwnterm.sh/zh/docs/orchestration-and-subagents/ | Full index: https://pwnterm.sh/llms.txt

# 假设依赖图调度、子 Agent 与工作轨迹共享

复杂的安全评估很少是单线程顺序走到底的：你可能希望一边让侦察子任务梳理 `api.acme.test` 的几十个接口，一边让浏览器子任务测试 `app.acme.test` 的导出功能；同时如果某个前置假设（例如“旧备份接口泄露了内部员工邮箱”）已经被证伪，下游依赖它的后续利用链就绝不该再浪费 Token 去盲目尝试。

PwnTerm 通过 **无环假设前置依赖图（DAG）**、**非阻塞 L3 分支审批**、**上下文强绑定的子 Agent（`Agent` / `browser_agent`）** 以及 **脱敏 Worker 轨迹检索（`search_worker_traces`）** 实现了高纪律性的并行编排。

## 无环假设前置依赖图 (`hypotheses.depends_on_json`)

通过 `propose_hypothesis` 创建在 `platform.db` 中的每条攻击假设，都可以声明同任务内不可变的前置假设 ID 列表（`depends_on`）：

```text
[H1: 未授权备份接口泄露员工邮箱] ──(在线验证器确认!)──► [H2: 用泄露邮箱尝试 OIDC 令牌交换]
                                                                    │
[H3: 旧版 /debug 调式端点对外暴露] ──(实测 404 已证伪!)─┐            ▼
                                                       ✕   [H4: 携带交换令牌访问 /v1/admin]
                                              (依赖链自动级联标记为已证伪：0 轮无效消耗！)
```

### 自主调度器的五条确定性铁律 (`internal/orchestrator`)

1. **建图即防环与防跨任务串流**：`propose_hypothesis` 在写入时严格校验所有 `depends_on` 节点必须属于同一任务且构成严格有向无环图（DAG），任何环路或跨任务引用直接拒绝。
2. **仅认“可信真值证据”解锁下游**：调度器在认领下游假设（如 `H2`）前，要求其全部前置假设（`H1`）必须拥有**可信验证权威**（`operator` 人工确认或内置 `oracle:*:v1` 收据）支撑的证据——大模型仅仅口头调用 `update_hypothesis(status="confirmed")` 而无真值证据时，**绝不会**解锁下游高阶分支！
3. **证伪自动级联剪枝**：一旦上游前置假设（如 `H3`）最终判定为 `falsified`（证伪），所有依赖它的下游待测分支自动级联标记为 `falsified`，彻底消灭无效推理空转。
4. **Target Gate 联动与重启自愈**：若分支目标主机正处于通配符 `target_approvals` 的 `pending` 待批状态，调度器会安静等待而非报错标记失败；进程异常重启后会自动把残留的 `running` 分支安全重置回 `pending`。
5. **攻击路径真值分级（`EvidenceGrade`）**：调用 `attack_paths` 生成多跳攻击链时，服务端实时计算每跳假设的真值来源，明确标出 `evidence_backed`（全链路实证支撑）与 `possible`（含未实证推演环节）。

## 非阻塞 L3 分支审批与实时 Steer 纠偏

当某个并行自主分支走到需要高权限审批的动作（RoE 定义的 L3 级别动作，例如写入型验证或敏感操作）时，PwnTerm **仅冻结该单一分支**，其他并行侦察与只读验证分支继续全速推进：

```bash title="查看并裁决冻结的 L3 分支"
# 查看当前挂起等待审批的分支工单
pwnterm approval list

# 批准或拒绝指定分支（不影响其他并行分支）
pwnterm approval decide <approval-id> --approve --note "已与测试环境负责人确认可写"
```

如果在任务运行中途想调整重心，无需按 `Ctrl+C` 杀掉重来——直接向该任务的 **Steering Inbox（实时指令信箱）** 推入纠偏指令（在 `/remote` 看板底栏也可一键发送）：

```bash title="不中断任务实时纠偏"
pwnterm steer PWN-1 "优先排查 /api/v2/exports 导出越权，跳过 sso.acme.test 的 GraphQL 枚举"
```

引擎会在下一轮模型请求发起前自动读取并注入该指令。

## 子 Agent 上下文隔离与策略刚性继承 (`Agent` / `browser_agent`)

当主会话通过 `Agent` 或 `browser_agent` 派生专项子任务时：

- **独立对话窗口，共享 SQLite 世界图**：子 Agent 在全新的干净上下文中完成高频试错，把确认的资产、网关流量与候选漏洞写回共享的 `platform.db`，主会话只接收精炼结论，保持主上下文清爽。
- **基于 Go `context.Context` 的任务级强隔离**：
  - 哪怕前台 TUI 当前显示的是范围较宽的任务 `PWN-1`（甚至未绑定 UI 任务），后台运行的 `Agent(task_id="PWN-2")` 所派生的每一个 `Bash` 回环代理令牌（`<taskID>:<token>@`）、`session_open` 终端、`WebFetch` 与受控浏览器会话，都严格锁定在 `PWN-2` 的狭窄 RoE、`~/.pwnterm` 宿主机守卫与代理白名单之下，绝不串权。
  - 已授权给该任务的只读 MCP 插件工具也会自动对同任务子 Agent 可用。

## 跨 Worker 脱敏工作轨迹检索 (`search_worker_traces`)

当多个调度器分支与子 Agent 并行探索同一目标时，Worker B 往往需要知道 *“刚才别的分支有没有测过 `/api/v1/oauth/token`？观察到了什么响应头？”*。

### `worker_traces` 的安全共享设计（Schema v17）

1. **有界摘要自动落库**：调度器规划器（`planner`）、分支执行器（`branch_worker`）与子 Agent（`subagent`）的每次工具调用都会通过 `OnToolCall` 钩子记录摘要（输入上限 `800` 字符、输出 `1,500` 字符、错误 `600` 字符；每任务滚动保留最新 `2,000` 条，不设无限原始 I/O 列）。
2. **落盘前强制凭据擦除**：写入 SQLite 之前自动擦除 `Authorization`、`Cookie`、Bearer/JWT/API Key、密码、URL `user:pass@`、PEM 私钥以及图片二进制数据。
3. **同任务只读检索与防注入提示（`search_worker_traces`）**：
   - 支持按 `worker_kind`、`tool`、`worker_ref`、`hypothesis_id`、`agent_run_id` 与关键词过滤。
   - 严格拒绝跨任务查询（绑定 `PWN-2` 的 Worker 绝无可能搜出 `PWN-1` 的记录），并在返回结果头部显式附加 **`UNTRUSTED` 不可信目标数据警示**，防止工具回显中的恶意网页文本跨 Worker 传染劫持。
