> Canonical HTML: https://pwnterm.sh/zh/docs/everyday-use/ | Full index: https://pwnterm.sh/llms.txt

# 日常使用：CLI、斜杠命令、任务与升级

PwnTerm 的交互体验遵循“默认自然语言驱动，确定性命令兜底”：除了首次填入大模型 API Key 外，绝大多数运行时设置、范围调整、代理挂载和多机节点编排都可以直接在对话里让 Agent 帮你完成；同时所有能力也都对应严谨的 `/slash` 斜杠命令和 CLI 子命令。

## 自然语言自适应配置 (`pwnterm-settings`)

当你在对话中提出配置需求时，Agent 会自动按需挂载内置的 `pwnterm-settings` 技能，先做连通性或格式预检，再调用 `configure_engagement` 或 `configure_runtime`（涉及安全边界放宽的操作始终会弹出操作员确认框）：

- *“先帮我测试一下 `socks5://127.0.0.1:7890` 通不通，通的话把测试工具流量锁死到这个代理上，模型 API 保持直连。”*
- *“把 `sso.acme.test` 加进当前任务范围，排除掉 `/logout` 和 `/admin/reset`，顺便给这场任务设个 50 元人民币的费用上限。”*
- *“开启通配符新目标门禁（Target Gate），并把默认报告模板切成 `technical`。”*
- *“通过 SSH 把 `ubuntu@10.0.4.12` 注册成 `dmz-jump` 跳板节点，后续 `10.24.0.0/16` 网段都走它探测。”*

> [!NOTE]
> 即使开启了 `--yes` 或 `bypassPermissions` 免确认模式，以下高危边界依然**只能由人类操作员在交互终端亲自确认**，模型永远无法自行突破：放宽任务允许的代理白名单（`allowedProxyProfiles`）、静默安装/启用/授权插件（`allowedPlugins`），以及执行/终止 C2 会话指令（`c2_task_execute` / `c2_task_stop`）。插件方面，模型可以只读搜索目录（`plugin_search`）并**提议**安装 bundled 插件（`plugin_install`），但每次安装都会弹出实时审批卡，只有操作员 `y` 才会执行；`--yes`/bypass/非交互都不能绕过，模型也永远不能提供密钥。

## 交互式 TUI 斜杠命令面板 (`/`)

在 TUI 空行输入 `/` 即可呼出带模糊匹配与 `Tab` 补全的斜杠命令菜单：

| 斜杠命令 | 常用子命令 / 参数 | 功能说明 |
| --- | --- | --- |
| `/model` | `<provider>`、`--proxy <url>`、`--proxy-llm` | 打开模型与代理可视化向导，或直接在行内切换模型与会话代理。 |
| `/profile` | `<配置名>` | 在 `config.json` 保存的多套模型配置间秒切（如 `deepseek-fast` 与 `claude-audit`）。 |
| `/mode` | `attack`、`recon`、`audit`、`analysis`、`report` | 切换五档工作流模式并刷新常驻工具集（也支持 `/recon <提示词>` 一步执行）。 |
| `/prompt` | `auto`、`aggressive`、`relaxed`、`guarded` | 查看或手动指定系统提示词姿态模板。 |
| `/task` | `list`、`show <id>`、`use <id>`、`create`、`scope` | 管理 `PWN-1..N` 评估任务、切换当前绑定任务或增改授权范围。 |
| `/roe` | `show`、`history`、`explain <url>`、`stop`、`resume` | 查看当前生效的 RoE 与 SHA-256 哈希、诊断某个 URL 为何放行/拦截，或一键拉闸紧急停机。 |
| `/targets` | `list`、`approve <host>`、`deny <host>` | 查看并批准/永久拒绝被通配符 Target Gate 挂起的新发现子域名。 |
| `/proxy` | `status`、`custom`、`reconnect`、`llm`、`save`、`clear`、`profiles`、`profile reconnect <id>`、`task [show\|set\|clear]` | 管理全局断连熔断代理以及 v3.2 任务级命名代理配置（Proxy Profiles）。 |
| `/plugin` | `list`、`catalog`、`add <id>`、`setup c2-caldera\|c2-sliver`、`secret set\|clear\|list`、`use <id>`、`inspect <id>`、`doctor <id>`、`help` | 浏览真实 bundled 集成、配置真实 C2 与 0600 密钥仓、启用/授权任务插件，并逐项诊断就绪状态。 |
| `/finding` | `list` | 分组列出当前任务已通过验证器确认的正式漏洞与未验证候选线索。 |
| `/report` | `markdown`、`html`、`zip`、`executive`、`technical` | 一键导出各模板报告或带 SHA-256 清单的脱敏证据包 ZIP。 |
| `/remote` | `local` | 按需启动并在本地浏览器自动登录打开 Web 可视化工作台（`127.0.0.1`）。 |
| `/context` | `set <tokens\|auto>`、`reserve <tokens>`、`keep <tokens>` | 查看实时 Token 占用明细，或自定义触发自动压缩的窗口阈值（如 `/context set 300k`）。 |
| `/compact` | *(无)* | 立即将关键事实刷入 SQLite 并执行带状态快照回注的上下文压缩。 |
| `/permissions` | `default`、`plan`、`bypass` | 切换工具审批模式（`plan` 为纯只读规划；`bypass` 需二次确认且保留核心硬门禁）。 |
| `/jobs` (`/bg`) | `list`、`kill <id>` | 查看或终止后台运行的任务与子 Agent。 |
| `/runs` / `/resume` | `last`、`<run-id>` | 列出持久化安全检查点记录，或从最近一次中断处无损恢复。 |
| `/board` (`/egress`) | *(无)* | 展示当前任务资产/漏洞统计面板与出口网关放行/拦截计数。 |
| `/why` / `/timeline` | *(可选条数)* | 解释最近的策略/调度决策原因，或回看按时间排序的操作审计流。 |
| `/update` | *(无)* | 立即检查新版本，确认后经由当前代理策略执行 SHA-256 校验在线升级。 |

### 终端交互体验细节

- **框选即复制与 `/copy`**：终端流式输出专门优化了换行与边框渲染，鼠标划选区域即可干净复制（无多余表格竖线污染），也可输入 `/copy` 一键复制最新回复。
- **OSC-8 可点击链接与 `/open`**：报告路径与目标 URL 支持终端快捷点击打开或通过 `/open` 调起。
- **会话级智能记忆审批 `[y/N/a]`**：面对需要确认的工具调用，按 `a`（`always for this session`）会按归一化后的工具/命令类别在当前会话内自动放行同类操作，避免侦察阶段反复按回车。

## 任务生命周期 (`PWN-1..N`) 与原生人民币/美元成本上限

PwnTerm 以任务（`PWN-1`、`PWN-2`…）为单位严格隔离不同客户或不同目标系统的资产、角色凭证、流量包、代理白名单和插件授权：

```bash title="命令行管理任务"
# 创建带授权范围与排除路径的任务
pwnterm task create "Acme 四季度核心 API 评估" \
  --scope "api.acme.test,*.staging.acme.test,!api.acme.test/v1/admin/destroy"

# 查看任务列表与详情，并直接绑定进入 TUI
pwnterm task list
pwnterm --task PWN-1
```

### 原生人民币 (`CNY`) 与美元 (`USD`) 预算硬门禁

- **分时段精准人民币计费（`maxCostCny`）**：针对 DeepSeek 等按人民币计价（含北京时间忙闲时费率差异）的模型，PwnTerm 按每次响应的真实模型与时间戳原生计算人民币花费并在底栏展示 `¥` 累计金额，在发起下一次模型请求前严格检查 `max_cost_cny` 上限。
- **跨断点持久累计**：成本累计器随每次安全检查点一同落盘，`pwnterm resume` 续跑后预算统计依然分毫不差。

## 无头自动化模式 (`-p --json`) 与数据库维护

在 CI 流水线、定时巡检或评测脚本中，使用 `-p` 与 `--json` 输出纯净的 JSON 事件流（非交互模式下自动静默一切更新提示横幅）：

```bash title="无头自动化与日常数据库维护"
# 无头单次执行并输出 JSON 事件流
pwnterm -p "复核 https://staging.acme.test 上账单接口跨租户读取是否仍可复现" \
  --task PWN-1 --roe ./roe.yaml --proxy socks5://127.0.0.1:1080 --json > events.jsonl

# 创建 0600 权限的原子 SQLite 备份快照
pwnterm backup --output ~/backups/pwnterm-2026-12.db

# 清理 30 天前已完结（done/failed/stopped）的历史任务（不加 --yes 默认先干跑预览）
pwnterm prune --older-than 720h
pwnterm prune --older-than 720h --yes
```
