> Canonical HTML: https://pwnterm.sh/zh/docs/reference-paths-and-config/ | Full index: https://pwnterm.sh/llms.txt

# 附录 A：目录路径、`config.json`、RoE 与环境变量参考

本附录汇总 PwnTerm `v3.5.1` 在 `~/.pwnterm` 下的全部文件与权限、完整的 `config.json`（版本 2）字段定义、交战规则（`RoE`）YAML/JSON 结构以及所有 `PWNTERM_*` 环境变量。

## `~/.pwnterm` 目录与文件权限字典 (`internal/storage`)

默认所有运行态数据均位于 `~/.pwnterm`（可通过环境变量 `PWNTERM_HOME` 指定其他路径）。所有敏感文件强制 `0600` 权限，目录强制 `0700` 权限。

| 相对 `$PWNTERM_HOME` 路径 | 权限 | 用途说明 |
| --- | --- | --- |
| `config.json` | `0600` | 核心配置文件：模型 `profiles`、`activeProfile`、`workflow`、`promptStyle`、Token 压缩预算、重试策略、全局 `proxy` 以及 v3.2 命名 `proxyProfiles`。 |
| `platform.db`（及 `-wal`、`-shm`） | `0600` | SQLite 攻防世界图（Schema v19）：任务、RoE 历史版本、Target Gate 审批、资产、角色凭证、流量、假设 DAG、漏洞、证据、验证收据、Worker 轨迹、节点、中继审计、C2 动作账本。 |
| `usage.db` | `0600` | Token 消耗明细与分时段原生人民币（CNY）/ 美元（USD）费用统计库。 |
| `audit.log` | `0600` | 仅追加写入的操作与安全事件审计日志。 |
| `plugin-lock.json` | `0600` | 插件原子锁文件：固化已安装插件的清单/文件/归档包 SHA-256、Ed25519 公钥指纹、启用开关与信任来源标记。 |
| `plugins/packages/<id>/<ver>/` | `0700` | 不可变插件解压目录（在 Seatbelt / `bubblewrap` 沙箱内仅以只读方式挂载）。 |
| `plugins/archives/` | `0700` | 留存的原始 `.zip` / `.pwnterm-plugin` 包与脱离签名 `.sig`，供 `pwnterm plugin verify` 随时复核。 |
| `plugin-keys/` | `0700` | 由 `pwnterm plugin keygen` 生成的操作员本地 Ed25519 密钥对（`<name>.key` PKCS#8 `0600` 私钥与 `<name>.pub` 公钥）；`default` 由 `plugin add`/`plugin setup` 自动创建。 |
| `plugin-env/<id>.env` | `0600`（目录 `0700`） | 操作员插件密钥仓：只存 manifest 声明的 `env:` refs（`permissions.secrets`）；原子/symlink-safe；进程 env 优先；随插件移除；值绝不打印或写入 manifest/lockfile/audit。 |
| `browser-profiles/<name>/` | `0700` | 受控浏览器命名持久化配置目录（可通过 `PWNTERM_BROWSER_PROFILES_DIR` 改路径；远端 Drone 按 `tasks/<sha256(taskID)[:32]>/<name>/` 隔离）。 |
| `scratchpad/` | `0700` | 工具受管临时文件目录（全局代理熔断断连时自动清空）。 |
| `backups/` | `0700` | `pwnterm backup` 创建的 `0600` 校验备份快照默认存放目录。 |
| `skills/` 与 `tools/` | `0700` | 操作员安装的外部工具适配器 `SKILL.md` 与 `tools/installed.json`（内置 11 套 `bughunt-*` 编译在二进制内，不可在此被覆盖）。 |
| `mcp.json` | `0600` | 通用操作员级 MCP Server 配置文件（`pwnterm mcp list`）。 |
| `update-check.json` | `0600` | 24 小时 TTL 静默版本检查缓存及 `dismissed_version` 忽略版本记录。 |
| `prompt-history.jsonl` | `0600` | 本地交互终端历史输入记录。 |

## `config.json` 完整配置规范（Version 2）

```json title="~/.pwnterm/config.json（全字段注释示例）"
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
    },
    "claude-backup": {
      "provider": "anthropic",
      "providerId": "anthropic",
      "apiKey": "sk-ant-...",
      "model": "claude-sonnet-4-20250514",
      "promptStyle": "guarded"
    }
  },
  "promptStyle": "auto",
  "workflow": "attack",
  "permissionMode": "default",
  "maxTurns": 0,
  "language": "zh-CN",
  "autoInstallDeps": false,
  "autoUpdateCheck": true,
  "contextWindow": 0,
  "contextReserveTokens": 16384,
  "keepRecentTokens": 24576,
  "retry": {
    "disabled": false,
    "maxRetries": 3,
    "baseDelayMs": 2000,
    "maxAgentDelayMs": 60000,
    "providerMaxRetries": 0
  },
  "proxy": {
    "url": "",
    "includeLlm": false
  },
  "proxyProfiles": {
    "corp-socks": {
      "url": "socks5h://${SOCKS_USER}:${SOCKS_PASS}@10.20.0.1:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1"],
      "description": "客户侧加白出口专线"
    },
    "burp": {
      "url": "http://127.0.0.1:8080",
      "description": "本地 Burp Suite Pro 监听"
    }
  }
}
```

### 关键配置项说明

| 字段名 | 取值与默认值 | 行为说明 |
| --- | --- | --- |
| `promptStyle` | `"auto"` \| `"aggressive"` \| `"relaxed"` \| `"guarded"` | `"auto"` 按模型服务商自动择优（本地权重 → `aggressive`；国内/区域云 → `relaxed`；海外托管模型 → `guarded`）。 |
| `workflow` | `"attack"` \| `"recon"` \| `"audit"` \| `"analysis"` \| `"report"` | 决定启动时的常驻工具集与工作流策略。 |
| `permissionMode` | `"default"` \| `"plan"` \| `"bypass"` | `"plan"` 为纯只读检视；`"bypass"` 开启时需操作员二次确认，且依然严格保留插件/代理白名单/C2 动作真人审批门禁。 |
| `maxTurns` | `int`（默认 `0` = 不限轮数） | 默认不设人为防御性轮数上限；仅在自动化脚本需要硬上限时设置正整数。 |
| `contextWindow` | `int`（默认 `0` = 自动读取模型真实窗口） | 当上下文达到 `有效窗口 - contextReserveTokens` 时自动触发抗损压缩。 |
| `proxyProfiles.<id>` | `http://`、`https://`、`socks5://`、`socks5h://` | 支持 `${ENV}` 内存变量注入与子进程环境剥离；注意命名代理不支持 `includeLlm: true`（模型 API 走代理请用全局 `proxy.includeLlm` 或 `--proxy-llm`）。 |

## 交战规则 (`--roe`) YAML / JSON 示例

```yaml title="roe.yaml"
version: 1
engagement: "Acme 集团四季度外网与核心 API 授权评估"
scope:
  include:
    - "api.acme.test"
    - "*.staging.acme.test"
    - "10.24.0.0/24"
  exclude:
    - "api.acme.test/api/v1/internal/purge"
    - "pci-prod.staging.acme.test"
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

## 全部环境变量速查 (`PWNTERM_*`)

| 环境变量名 | 作用说明 |
| --- | --- |
| `PWNTERM_HOME` | 覆盖默认的 `~/.pwnterm` 运行数据根目录。 |
| `PWNTERM_EGRESS_PROXY` | 通过环境变量直接锁定当前会话的工具出口代理（自动启用断连即锁死熔断）。 |
| `PWNTERM_NO_UPDATE_CHECK` / `PWNTERM_UPDATE_CHECK` | 设 `PWNTERM_NO_UPDATE_CHECK=1` 或 `PWNTERM_UPDATE_CHECK=0` 关闭后台 24h 静默版本检查。 |
| `PWNTERM_WEB_UPDATE` | 设 `0` 禁用 `/remote` 与 `pwnterm hub` 网页端的一键在线自更新按钮。 |
| `PWNTERM_DAEMON_TOKEN` | 预设 `pwnterm daemon` 的访问认证令牌。 |
| `PWNTERM_HUB_ADMIN_USER` / `PWNTERM_HUB_ADMIN_PASS` | 预设 `pwnterm hub` 管理员账号与密码（密码至少 8 位）。 |
| `PWNTERM_TELEGRAM_TOKEN` / `PWNTERM_TELEGRAM_CHAT_ID` | `pwnterm daemon` 可选绑定的 Telegram 机器人 Token 与唯一授权操作员 Chat ID。 |
| `PWNTERM_BROWSER_HEADED` | 设 `1` / `true` 让受控浏览器默认以可见桌面窗口启动。 |
| `PWNTERM_BROWSER_PROFILES_DIR` | 覆盖受控浏览器命名持久化 Profile 的存储目录。 |
| `PWNTERM_BROWSER_RECORDING` | 设 `0` 关闭本地受控浏览器活跃标签页的 300 帧 JPEG 录屏环形缓存。 |
| `PWNTERM_PROOF_IDENTITIES_FILE` | 指定 `pwnterm proof replay` 默认读取的重放角色凭证文件路径。 |
