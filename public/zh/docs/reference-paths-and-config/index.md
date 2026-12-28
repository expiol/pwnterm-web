> Canonical HTML: https://pwnterm.sh/zh/docs/reference-paths-and-config/ | Full index: https://pwnterm.sh/llms.txt

# 附录 A：目录路径、`config.json`、RoE 与环境变量参考

本附录汇总 PwnTerm `v3.9.0` 在 `~/.pwnterm` 下的目录权限、`config.json`（v2）配置字段、交战规则（`RoE`）结构与 `PWNTERM_*` 环境变量。

## `~/.pwnterm` 目录与权限字典 (`PWNTERM_HOME`)

所有运行态数据默认位于 `~/.pwnterm`（敏感文件强制 `0600`，目录强制 `0700`，对 Agent 工具全量硬封锁）：

| 相对 `$PWNTERM_HOME` 路径 | 权限 | 用途说明 |
| --- | --- | --- |
| `config.json` | `0600` | 模型 `profiles`、`activeProfile`、`workflow`、`promptStyle`、压缩预算、重试策略、全局 `proxy` 与命名 `proxyProfiles`。 |
| `platform.db`（及 `-wal`、`-shm`） | `0600` | SQLite 攻防世界图核心索引（`Schema v22`，32 张关系/FTS5/权威真值表）：任务、RoE 版本链、Target Gate、资产、身份、`traffic` + FTS5 `traffic_fts`、OAST、签名变异器、竞态账本、`resource_objects`、`vuln_advisories`、假设 DAG、漏洞/证据与真值收据账本。 |
| `engagements/<PWN-N>/` | `0700` | 任务级混合存储目录（文件 `0600`）：`engagement.json`、`topology.json` / `topology.jsonl`（`pwnterm.topology/1` 4 分区拓扑）、`evidence/<evd_id>.json`（`pwnterm.evidence/1` 图原生证据）、`runs/<run_id>.jsonl` 哈希链轨迹、`sessions/<ses_id>.cast`（asciinema v2 终端录像）与 `traces/`。 |
| `usage.db` / `audit.log` | `0600` | 分时段原生人民币（CNY）/ 美元（USD）计费库与仅追加安全审计日志。 |
| `plugin-lock.json` | `0600` | 已安装插件的清单/文件/归档 SHA-256、公钥指纹与启用状态原子锁文件。 |
| `plugins/packages/` & `archives/` | `0700` | 不可变插件只读挂载目录与原始 `.pwnterm-plugin` / `.sig` 留存归档。 |
| `plugin-keys/` & `plugin-env/<id>.env` | `0700` / `0600` | 操作员本地 Ed25519 签名密钥对（`default.key` 自动创建）与仅注入声明 `env:VAR` 的插件密钥仓。 |
| `skills/` & `tools/installed.json` | `0700` / `0600` | 已安装的 40 个红队 CLI 适配器 `SKILL.md`（通过 `pwnterm tools install` 或真人 `[y/N]` 审批 `tool_install` 写入；内置 15 套 `bughunt-*` 与 `pwnterm-*` 核心技能不可覆盖）。 |
| `browser-profiles/<name>/` | `0700` | 受控 Chrome 命名持久化配置（远端 Drone 按任务 SHA-256 哈希子目录隔离）。 |
| `scratchpad/` & `backups/` | `0700` | 受管临时目录（全局代理熔断断连时自动清空）与 `pwnterm backup` `0600` 快照目录。 |
| `mcp.json` / `update-check.json` / `prompt-history.jsonl` | `0600` | 操作员通用 MCP 配置、24h 静默版本检查缓存与终端输入历史。 |

## `config.json` 规范（Version 2）

```json title="~/.pwnterm/config.json"
{
  "version": 2,
  "activeProfile": "deepseek-main",
  "profiles": {
    "deepseek-main": {
      "provider": "openai-compatible",
      "providerId": "deepseek",
      "baseUrl": "https://api.deepseek.com/v1",
      "apiKey": "sk-...",
      "model": "deepseek-chat",
      "promptStyle": "auto",
      "fallbacks": ["claude-backup"]
    }
  },
  "promptStyle": "auto",
  "workflow": "attack",
  "permissionMode": "default",
  "maxTurns": 0,
  "language": "zh-CN",
  "autoUpdateCheck": true,
  "contextWindow": 0,
  "contextReserveTokens": 16384,
  "keepRecentTokens": 24576,
  "proxy": {"url": "", "includeLlm": false},
  "proxyProfiles": {
    "corp-socks": {
      "url": "socks5h://${SOCKS_USER}:${SOCKS_PASS}@10.20.0.1:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1"]
    },
    "burp": {"url": "http://127.0.0.1:8080"}
  }
}
```

- **核心字段**：`promptStyle`（`auto|aggressive|relaxed|guarded`）；`workflow`（`attack|recon|audit|analysis|report`）；`permissionMode`（`default|plan|bypass`，`bypass` 仍保留插件/工具安装/代理扩权/C2 真人审批）；`contextWindow`（`0` = 按模型元数据自动识别，触达 `窗口 - contextReserveTokens` 触发压缩）；`proxyProfiles` 不支持 `includeLlm: true`（模型流量走代理请用全局 `proxy.includeLlm` 或 `--proxy-llm`）。

## 交战规则 (`--roe`) 示例与 `PWNTERM_*` 环境变量

```yaml title="roe.yaml"
version: 1
engagement: "Acme 四季度核心 API 授权评估"
scope:
  include: ["api.acme.test", "*.staging.acme.test", "10.24.0.0/24"]
  exclude: ["api.acme.test/api/v1/internal/purge", "pci-prod.staging.acme.test"]
  allowed_ports: [80, 443, 8080, 8443, 6379]
  allow_private_ips: true
window:
  not_before: "2026-12-01T00:00:00Z"
  expires_at: "2026-12-31T23:59:59Z"
limits:
  max_requests_per_second: 25
policies:
  allow_destructive: false
  allow_dos: false
  target_gate: true
```

| 环境变量 | 说明 |
| --- | --- |
| `PWNTERM_HOME` | 覆盖默认的 `~/.pwnterm` 数据根目录。 |
| `PWNTERM_EGRESS_PROXY` | 锁定会话工具出口代理（自动启用断连熔断）。 |
| `PWNTERM_NO_UPDATE_CHECK` / `PWNTERM_WEB_UPDATE` | 设 `PWNTERM_NO_UPDATE_CHECK=1` 关后台更新检查；设 `PWNTERM_WEB_UPDATE=0` 禁用网页端热更新。 |
| `PWNTERM_DAEMON_TOKEN` / `PWNTERM_HUB_ADMIN_USER` / `PWNTERM_HUB_ADMIN_PASS` | 预设 `daemon` 访问令牌或 `hub` 管理员凭据（密码 ≥8 位）。 |
| `PWNTERM_TELEGRAM_TOKEN` / `PWNTERM_TELEGRAM_CHAT_ID` | `daemon` 绑定的 Telegram Bot Token 与唯一授权 Chat ID。 |
| `PWNTERM_BROWSER_HEADED` / `PWNTERM_BROWSER_PROFILES_DIR` / `PWNTERM_BROWSER_RECORDING` | 受控浏览器默认有头开关（`1`）、Profile 存储目录覆盖、本地 300 帧录屏开关（`0` 关闭）。 |
| `PWNTERM_PROOF_IDENTITIES_FILE` / `PWNTERM_TRACE_FILE` | `pwnterm proof replay` 默认角色映射文件；无凭据模型请求元数据追踪输出路径。 |
