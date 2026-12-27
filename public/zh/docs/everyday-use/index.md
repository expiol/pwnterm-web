> Canonical HTML: https://pwnterm.sh/zh/docs/everyday-use/ | Full index: https://pwnterm.sh/llms.txt

# 日常使用：CLI、斜杠命令、任务与升级

PwnTerm 采用“自然语言驱动 + 确定性命令兜底”：日常设置、范围增改、代理绑定与跳板机编排均可直接在对话中由 `pwnterm-settings` 技能预检执行，所有操作同时对应 `/slash` 命令与 25 个 CLI 子命令。

## 自然语言配置与不可绕过的真人审批红线

你可以在对话中直接下达：*“测试 `socks5://127.0.0.1:7890` 并锁死工具流量”*、*“把 `sso.acme.test` 加入范围、排除 `/logout`，设 50 元人民币预算上限”* 或 *“缺 `ffuf` 的话帮我装一下”*。

> [!IMPORTANT]
> 即使开启 `--yes` 或 `bypassPermissions`，以下动作**永远必须在交互终端由真人现场确认**，模型绝无可能静默突破：扩大任务代理白名单（`allowedProxyProfiles`）、通过 `tool_install` 安装外部 CLI 工具包、通过 `plugin_install` 安装内置插件、修改 `allowedPlugins`，以及执行/停止 C2 指令（`c2_task_execute` / `c2_task_stop`）。

## 交互式 TUI 斜杠命令速查 (`/`)

| 命令 | 常用参数 | 说明 |
| --- | --- | --- |
| `/model` / `/profile` | `<provider>`、`--proxy <url>`、`<profile>` | 切换模型与会话代理，或在 `config.json` 多套模型档位间秒切。 |
| `/mode` / `/prompt` | `attack\|recon\|audit\|analysis\|report`、`auto\|aggressive\|relaxed\|guarded` | 切换工作流姿态（支持 `/recon <提示词>` 单步执行）或提示词模板。 |
| `/task` | `list`、`show <id>`、`use <id>`、`create`、`scope` | 管理 `PWN-1..N` 任务隔离单元与授权范围。 |
| `/roe` | `show`、`history`、`explain <url>`、`stop`、`resume` | 查看 RoE 版本哈希、诊断 URL 放行/拦截原因或一键拉闸停机。 |
| `/targets` | `list`、`approve <host>`、`deny <host>` | 裁决通配符 Target Gate 挂起的新发现子域名。 |
| `/proxy` | `status`、`custom`、`reconnect`、`llm`、`profiles`、`profile reconnect <id>`、`task [show\|set\|clear]` | 管理全局断连熔断代理与任务级命名 `ProxyProfiles`。 |
| `/plugin` | `list`、`catalog`、`add <id>`、`setup`、`secret`、`use`、`inspect`、`doctor` | 配置内置插件、真实 C2 与 `0600` 密钥仓，逐项排查沙箱与授权状态。 |
| `/finding` / `/report` | `list`、`markdown`、`html`、`zip`、`executive`、`technical` | 查看已验证真值漏洞 vs 候选线索，导出三档报告或脱敏证据包。 |
| `/remote` | `local` | 按需在 `127.0.0.1` 拉起自动鉴权的 Web 可视化工作台。 |
| `/context` / `/compact` | `set <tokens\|auto>`、`reserve`、`keep` | 查看 Token 明细、调整压缩阈值，或立即刷盘执行状态回注压缩。 |
| `/permissions` | `default`、`plan`、`bypass` | 切换工具确认级别（`plan` 为只读规划；交互审批支持 `[y/N/a]` 会话同类记忆）。 |
| `/jobs` / `/runs` / `/resume` | `list`、`kill <id>`、`last`、`<run-id>` | 管控后台子任务，或从最近一次持久化检查点无损续跑。 |
| `/board` / `/why` / `/timeline` | *(可选条数)* | 查看资产/漏洞/出口网关统计（含范围漂移告警）、调度原因与审计时间线。 |
| `/copy` / `/open` / `/update` | *(无)* | 干净复制最新回复（TUI 原生支持无竖线框选复制）、打开报告链接或 SHA-256 在线自升级。 |

## 任务隔离、CNY/USD 预算门禁与无头运维

每个 `PWN-N` 任务独立隔离资产、身份、流量、代理与插件授权；针对 DeepSeek 等人民币计价模型支持按时段费率精准累计 `¥` 花费并在超限前硬阻断（跨 `resume` 持久累计）。

```bash title="任务创建、无头 JSON / 物理只读审计与数据库维护"
# 创建带范围与禁测路径的任务并绑定启动
pwnterm task create "Acme 核心 API 评估" --scope "api.acme.test,*.staging.acme.test,!api.acme.test/v1/admin/destroy"
pwnterm --task PWN-1

# 无头自动化输出 JSON 事件流
pwnterm -p "复核账单接口跨租户越权是否已修复" --task PWN-1 --roe ./roe.yaml --proxy socks5://127.0.0.1:1080 --json > events.jsonl

# 物理级只读复盘 / 禁用特定工具（即使加 --yes 也绝不挂载或放行写操作与主动发包）
pwnterm --task PWN-1 --readonly -p "汇总已捕获流量中的跨角色 ID 流图与未验证候选"
pwnterm --task PWN-1 --disallow-tools Bash,Write,Edit

# 对抗式复核候选漏洞、0600 热备份与历史已完结任务清理（默认先干跑）
pwnterm review --task PWN-1 --exit-code
pwnterm backup --output ~/backups/pwnterm.db
pwnterm prune --older-than 720h --yes
```
