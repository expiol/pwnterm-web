> Canonical HTML: https://pwnterm.sh/zh/docs/plugins-overview/ | Full index: https://pwnterm.sh/llms.txt

# 插件平台安全架构与真实插件配置

PwnTerm 插件平台（`internal/plugin`）支持按需扩展战术 Playbook、纯占位符报告模板、只读 MCP 情报查询器，以及带逐次真人审批的 C2 桥接器（MITRE Caldera、Sliver 或自建服务），从根源杜绝开放插件市场常见的供应链投毒与提示注入提权。**核心评估功能无需安装任何插件。**

## 五项安全铁律与四层串联门禁

1. **无静默模型安装**：模型可通过常驻只读 `plugin_search` 搜索目录，并通过 `plugin_install`（仅主交互会话）**提议**安装内置第一方插件；每次提议强制弹出真人 `[y/N]` 审批卡（一次性 2 分钟请求绑定票据，`--yes` / `bypassPermissions` / 非交互 / 子 Agent / `plan` / `--readonly` 一律拒绝），且 `Bash` 子进程调用 `pwnterm plugin` 会被 `agentguard` 哨兵拦截。
2. **不可变锁文件、零安装钩子**：插件解压至只读目录 `~/.pwnterm/plugins/packages/<id>/<version>/` 并固化 SHA-256 至 `0600` 的 `plugin-lock.json`；无远程市场、无自动升级、无 `postinstall` 脚本。
3. **可执行插件强制验签**：内容包强制 SHA-256 锁定；`stdio-mcp`、`http-mcp`、`c2-adapter` 强制校验 Ed25519 / minisign 签名（信任本地 keyring、`--pubkey` 固定公钥或内置官方公钥）。
4. **第三方二进制强制 OS 内核沙箱**：`entrypoint.type = "binary"` 仅能在 macOS Seatbelt 或 Linux `bubblewrap` 默认拒绝沙箱内启动，无沙箱后端直接失败关闭。
5. **操作员独占 `0600` 密钥仓**：API Key / Token 仅由操作员隐藏输入存入 `~/.pwnterm/plugin-env/<id>.env`（`0600`），仅注入清单声明的 `env:VAR`，绝不写入清单、锁文件、日志或模型上下文。

**四层运行时授权门禁**：每次调用必须同时满足 **(1) 锁文件哈希与签名校验通过** → **(2) 全局已启用** → **(3) 任务 `allowedPlugins` 与插件 `allowedTasks` 双向显式放行** → **(4) 单次调用策略通过**（MCP 强制只读且 `scopeArgs` 过 Target Gate/代理守卫；`c2_task_execute` / `c2_task_stop` 每次弹出完整命令真人审批卡）。

## 5 个内置第一方插件 (`pwnterm plugin catalog`)

| 插件 ID | 类型 | 用途说明 | 前置要求 |
| --- | --- | --- | --- |
| **`c2-caldera`** | `c2-adapter` | MITRE Caldera REST v2 桥接（会话、abilities、operations 执行与输出）。 | Caldera URL + `CALDERA_API_KEY`（由 `plugin setup` 写入网络白名单与密钥仓）。 |
| **`c2-sliver`** | `c2-adapter` | 内存校验 Sliver operator `.cfg`（JSON+PEM），对接操作员 HTTP/JSON bridge。 | `.cfg` 路径 + bridge URL（可选 `SLIVER_BRIDGE_TOKEN`）。 |
| **`mcp-cve-kb`** | `stdio-mcp` | 内置离线 CVE 检索示例（`mcp__mcp-cve-kb__lookup-cve` / `search-cves`）。 | 无（开箱即用）。 |
| **`playbook-authz-review`** | `playbook` | 权限边界审计方法论扩展包，授权后按 `plugin:playbook-authz-review` 加载。 | 无（只读内容包）。 |
| **`report-executive-brief`** | `report` | 纯占位符高管简报模板，由操作员 `pwnterm plugin render` 离线渲染。 | 无（零脚本执行）。 |

## 快速配置：真实 C2、密钥仓与自定义包

```bash title="查看目录、添加内置插件与配置真实 C2"
pwnterm plugin catalog
pwnterm plugin add mcp-cve-kb --task PWN-1

# 配置真实 C2：校验 HTTPS/回环 URL、重写 permissions.network、本地密钥签名、隐藏录入密钥并授权任务
pwnterm plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1
pwnterm plugin setup c2-sliver --config ~/sliver.cfg --bridge-url https://bridge.example:8443 --task PWN-1

# 管理 ~/.pwnterm/plugin-env/<id>.env (0600) 密钥仓（仅回显 set/not set 状态，绝不打印明文）
pwnterm plugin secret set c2-caldera CALDERA_API_KEY
pwnterm plugin secret list c2-caldera

# 一键校验、安装、启用并授权自定义 .pwnterm-plugin 签名包（外部签名者加 --pubkey ./signer.pub）
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1
```

## TUI `/plugin` 与 `plugin doctor` 逐项排障

在 TUI 内可直接使用 `/plugin catalog|add|setup|secret|use|list|inspect|doctor|help`（未知参数严格拒绝，绝不静默忽略）。当插件工具未挂载或拒绝启动时，运行：

```bash
pwnterm plugin doctor c2-caldera --task PWN-1
```

`doctor` 会按 **锁文件摘要 → 签名有效性 → 全局启用 → 任务双向授权 → Seatbelt/`bwrap` 沙箱后端 → `env:VAR` 密钥就绪度 → C2 URL/网络白名单与代理熔断兼容** 逐项输出 `✓ / ✗ / ○` 及精确修复命令。
