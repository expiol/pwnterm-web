> Canonical HTML: https://pwnterm.sh/zh/docs/orchestration-and-subagents/ | Full index: https://pwnterm.sh/llms.txt

# 假设依赖图调度、子 Agent 与工作轨迹共享

复杂评估需要多线并行（例如一边梳理 API 路由、一边驱动受控浏览器测导出），同时一旦某个前置假设被证伪，依赖它的下游利用链必须立刻剪枝止损。PwnTerm 通过 **无环假设依赖图（DAG）**、**非阻塞 L3 分支审批**、**任务强绑定的子 Agent** 与 **脱敏轨迹共享** 实现高纪律并行编排。

## 无环假设依赖图 (`hypotheses.depends_on_json`) 与事实溯源

通过 `propose_hypothesis` 创建的攻击假设可声明同任务前置依赖列表（`depends_on`），由自主调度器（`internal/orchestrator`）严格执行五项铁律：

1. **建图防环与同任务隔离**：写入时强制校验所有依赖节点同属一个任务且构成严格有向无环图（DAG）。
2. **可信真值与事实溯源解锁（`VerifyFactProvenance`）**：调度器仅当前置假设持有**可信验证权威**（`operator` 确认或 7 大内置 `oracle:*:v1` 收据）且关联事实通过真实来源溯源校验时，才解锁认领下游分支——模型仅口头把假设标为 `confirmed` 绝不触发下游执行。
3. **证伪级联剪枝**：上游假设一旦判定为 `falsified`，所有依赖它的待测下游分支自动级联标为 `falsified`，零无效 Token 空转。
4. **Target Gate 等待与崩溃自愈**：目标主机处于通配符 `pending` 待批状态时安静挂起等待；异常重启后自动将残留 `running` 分支安全重置为 `pending`。
5. **攻击路径真值分级（`EvidenceGrade`）**：`attack_paths` 读取时实时核验整条链路，明确区分全链路实证的 `evidence_backed` 与含推演环节的 `possible`。

## 非阻塞 L3 分支审批与实时 Steer 纠偏

当某个并行分支触及 RoE 定义的 L3 高敏感动作时，仅挂起该单一分支，其余侦察与只读验证分支继续推进；运行中途也可随时通过 **Steering Inbox** 注入方向纠偏指令而无需中断重来：

```bash title="裁决挂起的 L3 分支与不中断实时纠偏"
pwnterm approval list
pwnterm approval decide <approval-id> --approve --note "测试环境负责人已授权写验证"

pwnterm steer PWN-1 "优先排查 /api/v2/exports 导出越权，跳过 sso.acme.test 的 GraphQL 枚举"
```

## 子 Agent 任务级强隔离与脱敏轨迹检索 (`search_worker_traces`)

- **干净上下文 + 任务策略刚性锁定（`Agent` / `browser_agent`）**：子 Agent 在独立上下文中高频试错并将资产/流量/候选写回共享 `platform.db`；即便前台 UI 绑定在宽范围任务 `PWN-1`，后台 `Agent(task_id="PWN-2")` 派生的回环代理令牌（`<taskID>:<token>@`）、持久终端、受控浏览器、只读插件与 `--readonly` / `--disallow-tools` 约束均严格锁定于 `PWN-2`。
- **预擦除密钥的跨 Worker 轨迹共享（`worker_traces`）**：规划器、分支 Worker 与子 Agent 的工具调用摘要（输入 ≤800 / 输出 ≤1,500 / 错误 ≤600 字符，每任务滚动保留最新 2,000 条）在落盘前**强制擦除** `Authorization`、`Cookie`、JWT/API Key、密码、URL `user:pass@` 与 PEM 私钥；`search_worker_traces` 严格限制同任务只读检索，并在结果头部附加 `UNTRUSTED` 不可信目标数据警示以防跨分支提示注入。
