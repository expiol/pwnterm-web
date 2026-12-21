> Canonical HTML: https://pwnterm.sh/zh/docs/plugins-overview/ | Full index: https://pwnterm.sh/llms.txt

# 插件平台安全架构与真实插件配置（`v3.5.1`）

PwnTerm 的插件平台（`v3.3`–`v3.5.1`，`internal/plugin`）支持为 PwnTerm 增加战术 Playbook、报告模板、只读 MCP 情报/资产查询器，以及带逐次审批门禁的 C2 桥接器（MITRE Caldera、Sliver 或自研系统）——同时避免开放式插件市场常见的供应链投毒与提示注入提权问题。**PwnTerm 核心功能不需要任何插件**；本页内容均为可选扩展。

## 核心安全原则

1. **操作员审批式变更（无静默模型安装）**：安装、启用、移除与任务级授权由操作员控制。模型可以用 `plugin_search` 只读搜索目录，并通过 `plugin_install` **提议**安装一个 bundled 第一方插件；但每次提议都会弹出实时审批卡，只有操作员输入 `y` 才会执行。`--yes`、`AutoApprove`、`bypassPermissions`、非交互/print/JSON/daemon、子 Agent 与 plan 模式都无法绕过；批准请求绑定一次性 2 分钟 ticket。模型永远不能提供密钥，也不能在审批流程之外 enable/remove 或扩大 `allowedPlugins`。模型在 `Bash` 中调用 `pwnterm plugin ...` 仍会被 `internal/plugin/agentguard.go` 哨兵拦截。
2. **无自动升级、无远程市场、无安装钩子**：插件包是不可变、SHA-256 固定的快照，解压至 `~/.pwnterm/plugins/packages/<id>/<version>/`，并原子记入 `0600` 的 `~/.pwnterm/plugin-lock.json`；安装过程不执行任何 `postinstall` 脚本。
3. **可执行类插件强制验签**：内容包（`playbook`、`report`）强制 SHA-256 固定；可执行类型（`stdio-mcp`、`http-mcp`、`c2-adapter`）必须通过密码学签名校验（Ed25519 / minisign）；`--pubkey` 操作员密钥与内置 official key 都是可接受信任源。
4. **第三方二进制强制 OS 内核沙箱**：`entrypoint.type = "binary"` 的插件只能在 macOS Seatbelt（`/usr/bin/sandbox-exec`）或 Linux `bubblewrap`（`bwrap`）中运行；没有可用沙箱后端时直接失败关闭。
5. **密钥归操作员**：API Key / Token 只由操作员输入（`plugin setup` 隐藏提示或 `/plugin secret set`），保存在 `~/.pwnterm/plugin-env/<id>.env`（文件 `0600`、目录 `0700`，原子、symlink-safe），并且只注入 manifest 声明的 `env:` refs；值不会进入 manifest、lockfile、audit 日志、doctor 输出或模型上下文。

## 四层串联授权门禁

任何一轮对话中，插件要加载内容或响应工具调用，必须穿过四道独立关卡：

```text
[第 1 层：已安装且锁文件哈希一致]
   清单、包内全部文件、归档包 SHA-256 与 Ed25519 签名与 plugin-lock.json 完全吻合
        │
        ▼
[第 2 层：全局已启用]
   操作员已启用（`plugin enable` / `plugin use` / `plugin add` / `plugin setup`，
   或经过操作员实时审批的 `plugin_install`）
        │
        ▼
[第 3 层：双向任务级显式授权]
   当前任务的 `allowedPlugins` 包含该插件（严格遵守 `TaskRestricted`）
   且插件侧 `allowedTasks`（若有限定）同样放行该任务
        │
        ▼
[第 4 层：单次调用运行时策略]
   • MCP：仅允许 readOnly=true，`scopeArgs` 通过 Target Gate 与代理熔断检查
   • C2：只读查询按任务放行；`c2_task_execute` / `c2_task_stop` 每次调用都必须
         在交互终端弹出完整参数审批单，由真人批准（任何自动模式一律拒绝）
```

## 内置第一方插件（5 个真实集成）

每个 `pwnterm` 二进制都内置 5 个第一方插件包；无需克隆仓库或联网即可查看目录（离线插件可直接安装）：

| 插件 ID | 类型 | 实际用途 | 需要什么 |
| --- | --- | --- | --- |
| **`c2-caldera`** | `c2-adapter` | MITRE Caldera REST API v2 适配器（`/api/v2/agents`、abilities、operations；`command_kind=shell\|ability`）。 | 你的 Caldera URL + `CALDERA_API_KEY`；`plugin setup` 会把 network allowlist 改成你的 endpoint。 |
| **`c2-sliver`** | `c2-adapter` | 在内存中校验真实 Sliver operator `.cfg`（绝不打印密钥），并对接你提供的 HTTP/JSON bridge。 | 你的 `.cfg` + bridge URL（可选 `SLIVER_BRIDGE_TOKEN`）；`plugin setup` 重写网络白名单。原生 Sliver gRPC 未打包。 |
| **`mcp-cve-kb`** | `stdio-mcp` | 内置离线 CVE 查询/搜索 fixture（`mcp__mcp-cve-kb__lookup-cve`、`mcp__mcp-cve-kb__search-cves`）；未声明工具会被丢弃。小型离线 fixture，不是实时 CVE 库。 | 无（内置 stdio）。 |
| **`playbook-authz-review`** | `playbook` | 示例 IDOR/BOLA 权限边界测试方法，授权后按需加载为 `plugin:playbook-authz-review`。 | 无（只读内容包）。 |
| **`report-executive-brief`** | `report` | 纯占位符替换的高管简报模板，由操作员用 `pwnterm plugin render` 渲染（零脚本执行）。 | 无（操作员 CLI 渲染）。 |

> [!NOTE]
> PwnTerm 自身 E2E 使用的内部 test-only adapter 不出现在 catalog、help、补全和 Agent 工具描述中，也不能通过正常命令安装。

## 真实 C2 配置 + 操作员密钥仓（`v3.5.1`）

用一条操作员命令配置真实 C2；密钥会被隐藏式询问并安全保存，不会写入 manifest 或日志：

```bash title="配置 + 安装 + 启用 + 授权真实 C2 适配器"
# Caldera：缺少 --url 时会询问；API key 使用隐藏输入
pwnterm plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1

# Sliver：你的 operator .cfg + 你的 HTTP/JSON bridge
pwnterm plugin setup c2-sliver --config ~/sliver.cfg --bridge-url https://bridge.example:8443 --task PWN-1
```

`plugin setup` 会：

1. 校验 URL/配置（非回环强制 https，回环允许 http；禁止 userinfo/query/fragment；拒绝 metadata/link-local；Sliver `.cfg` 校验 JSON + PEM）；
2. 把 `permissions.network` 改为 URL 的 `host:port`，重写 bundled manifest，并用本地 operator key（`~/.pwnterm/plugin-keys/default.key`，首次自动创建；`official=false`）签名；
3. 通过 `Store.Install` 安装、启用，并在提供 `--task` 时授权任务；相同配置幂等复用，不同配置会被拒绝，需要先 `plugin remove`；
4. 将 API key/bridge token（以及 URL/配置路径）存入操作员 plugin-env，打印可用工具和 `doctor` 下一步。

常用 flag：`--dry-run`（只校验/打印计划，不写盘）、`--no-store`（不写 env 文件，打印 export 指引；若旧文件仍在会警告）、`--api-key-env <VAR>` / `--api-key-stdin`、`--bridge-token-env <VAR>` / `--bridge-token-stdin`、`--key <name|path>`。

```text title="操作员 plugin-env 密钥仓"
~/.pwnterm/plugin-env/<id>.env     # 0600（目录 0700），原子、symlink-safe
```

- 只保存/注入 manifest 声明的 `permissions.secrets`（`env:VAR`）；进程环境变量优先于存储值。
- `plugin remove` 会删除该插件的 env 文件；`/plugin secret clear <id> [VAR]` 可显式清除。
- `pwnterm plugin secret set|clear|list <id> ...`（TUI：`/plugin secret set|clear|list`）；`set` 使用隐藏输入，脚本可用 `--stdin`；`list` 只显示变量名与 `set (env)` / `set (stored, hidden)` / `not set`。
- `plugin doctor` 显示 `set (stored, hidden)` / `set (env)` / `not set`，绝不打印值。
- 目前 `http-mcp` 不支持声明 `env:` secrets（没有 header 注入映射）；PwnTerm 会拒绝这种 manifest，而不是假报就绪。

## Bundled `plugin add` 与自定义插件 `plugin use`

```bash title="离线 bundled 第一方插件"
pwnterm plugin catalog
pwnterm plugin add mcp-cve-kb --task PWN-1 --dry-run
pwnterm plugin add mcp-cve-kb --task PWN-1
```

`plugin add` 安装 bundled 第一方包、启用并（可选）授权任务；使用持久本地 operator key（自动创建 `default`；`official=false`），仍完整执行 `Store.Install`/签名/lockfile 校验。`c2-caldera`/`c2-sliver` 必须用 `plugin setup`（需要你的真实 endpoint/配置）。

自己的插件目录、`.zip` 或已签名的 `.pwnterm-plugin` 单文件包：

```bash title="干跑预览，再校验 + 安装 + 启用 + 授权"
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./team-recon.pwnterm-plugin --task PWN-1
```

> [!TIP]
> 本地 keyring（`~/.pwnterm/plugin-keys/`）签名的 bundle 自动信任；外部协作者密钥签名的可执行 bundle 需要显式传 `--pubkey ./teammate.pub`（以及可选 `--sha256 <digest>`）。未知可执行 signer 会被拒绝；内容包会打印 fingerprint。

## Agent 辅助发现 + 操作员审批安装（`v3.5.1`）

当用户需要核心工具覆盖不了的能力时，Agent 可以搜索插件目录并提议真实集成：

- **`plugin_search`**（`read-only`，常驻，main + 子 Agent）：按能力/关键词（`caldera`、`sliver`、`c2`、`cve`、`mcp`、`playbook`、`report` 等）搜索真实 bundled catalog 与已安装插件。返回 id、类型、要求、能力、安装/启用状态、当前执行任务的实时授权状态、secret 环境变量**名称**的 set/missing（绝不返回值），以及 `can_install`/下一步命令。隐藏 test adapter 与任意 bundle 永不返回。
- **`plugin_install`**（仅主 Agent，`ToolSearch "plugin_install"` 发现）：让 Agent **提议**为任务安装一个 bundled 第一方插件（`mcp-cve-kb`、playbook/report 包，或带 `url` 的 `c2-caldera` / 带 `config` + `bridge_url` 的 `c2-sliver`）。审批卡之前，PwnTerm 会检查任务 RoE（kill-switch、过期、显式 `local_admin` deny）并附加 taint/injection 警告；非交互/print/JSON/daemon/子 Agent/plan 会在读取任何配置文件**之前**被拒绝。审批卡展示插件 id/版本/类型、bundled 来源 + SHA-256、权限/网络/secret 名称、任务、URL/config/bridge URL 与动作（install + enable + task allow）。只有操作员现场输入 `y` 才会执行；批准是一次性、2 分钟、绑定该请求的 ticket。`--yes`/AutoApprove/bypassPermissions 不能绕过。模型永远不提供 API Key/Token；缺少必要 secret 时返回给操作员的精确 `/plugin secret set <id> <VAR>` 命令。C2 `execute`/`stop` 仍需各自逐次审批。

对话示例：

```text
用户：我想接 Caldera 做 C2。
Agent：[plugin_search query="caldera"] 找到 c2-caldera，需要你的 Caldera URL + API key。
Agent：[plugin_install {id:"c2-caldera", url:"https://caldera.example:8443", task:"PWN-1"}]
操作员：[审批卡] y
Agent：已安装并授权。请运行：/plugin secret set c2-caldera CALDERA_API_KEY
用户：[在 /plugin secret set 中输入隐藏密钥]
Agent：[c2_list_sessions] ... 之后 c2_task_execute 每次仍需实时审批。
```

## 交互式 TUI `/plugin` 命令

```text title="TUI /plugin 速查"
/plugin                         # 核心就绪状态 + 真实接入入口（不再列 demo）
/plugin catalog                 # bundled 第一方插件、要求、add/setup 命令
/plugin add mcp-cve-kb --task PWN-1
/plugin setup c2-caldera --url https://caldera.example:8443 --task PWN-1
/plugin secret set c2-caldera CALDERA_API_KEY
/plugin secret list c2-caldera
/plugin use <id|.pwnterm-plugin> --task PWN-1
/plugin list
/plugin inspect <id> --task PWN-1
/plugin doctor <id> --task PWN-1
/plugin help
```

参数与 flag（`--task`、`--dry-run`、`--no-store`、`--key`、`--pubkey`、`--sha256` 等）会被严格解析；未知 flag/多余参数会被拒绝，不会静默忽略。

## 用 `plugin doctor` 排障

插件工具不出现或拒绝启动时，运行 `pwnterm plugin doctor <id> --task <task-ref>`（或 `/plugin doctor <id>`）。它逐项输出 `✓ / ✗ / ○`，绝不回显 secret 值，并打印**精确的下一步命令**：

1. 已安装且 manifest/文件/归档摘要与 `plugin-lock.json` 一致；
2. 签名验证通过（`stdio-mcp`、`http-mcp`、`c2-adapter`）；
3. 全局已启用；
4. 插件侧 `TaskRestricted` 锁与任务授权；
5. OS 内核沙箱后端（`sandbox-exec` / `bwrap`）可用（`entrypoint.type=binary`）；
6. 所需 `permissions.secrets`（`env:VAR`）已设置（env 或 stored）及 egress/network 策略；
7. C2 endpoint/config/network 就绪（URL 策略、Sliver 配置结构、network allowlist）。

不带 `--task` 时 doctor 报告 `READY` / `NOT READY`，并要求至少有一个任务授权该插件；带 `--task` 时报告 `USABLE` / `NOT USABLE`。
