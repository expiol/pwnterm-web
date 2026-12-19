> Canonical HTML: https://pwnterm.sh/zh/docs/plugins-overview/ | Full index: https://pwnterm.sh/llms.txt

# 插件平台安全架构与 v3.5 快速上手

PwnTerm 的插件平台（`v3.3`–`v3.5`，`internal/plugin`）允许红队与安全工程团队为 PwnTerm 定制专属战术 Playbook、合规报告模板、只读 MCP 情报/资产查询器，以及带逐次审批门禁的 C2 桥接器（MITRE Caldera、Sliver 或自研系统）——同时从根源上堵死了开放式插件市场常见的供应链投毒与提示注入提权漏洞。

## 四条不可妥协的安全铁律

1. **仅限操作员管控（零模型自安装）**：只有人类操作员能安装、启用、禁用或把插件授权给某个任务。运行时哨兵（`internal/plugin/agentguard.go`）会直接拦截大模型在 `Bash` 或持久终端内偷调 `pwnterm plugin ...` 或 `pwnterm tools ...` 的任何企图；哪怕开启 `--yes` 或 `bypassPermissions` 也绝不能自动扩大任务的 `allowedPlugins` 白名单。
2. **无自动升级、无远程暗装市场、零安装钩子脚本**：插件包以不可变快照形式解压至 `~/.pwnterm/plugins/packages/<id>/<version>/`，所有文件摘要与公钥指纹原子固化在 `0600` 权限的 `~/.pwnterm/plugin-lock.json` 中；安装过程绝不执行任何 `postinstall` 脚本。
3. **可执行类插件强制验签**：纯内容包（`playbook`、`report`）强制绑定 SHA-256 哈希；凡涉及进程或网络调用的可执行类型（`stdio-mcp`、`http-mcp`、`c2-adapter`）在安装和每次启用时都**必须通过密码学数字签名校验**（Ed25519 / minisign）。
4. **第三方二进制强制关进 OS 内核沙箱**：任何 `entrypoint.type = "binary"` 的二进制插件**只能在 macOS Seatbelt（`/usr/bin/sandbox-exec`）或 Linux `bubblewrap`（`bwrap`）默认拒绝内核沙箱中启动**；若当前环境无可用沙箱后端则直接失败关闭，绝不裸跑。

## 四层串联授权门禁

在任何一轮对话中，一个插件想要加载内容或响应工具调用，必须同时穿过四道独立关卡：

```text
[第 1 层：已安装且锁文件哈希一致]
   清单、包内全部文件、归档包 SHA-256 与 Ed25519 签名与 plugin-lock.json 完全吻合
        │
        ▼
[第 2 层：全局已启用]
   操作员显式处于启用态 (`plugin enable` / `plugin use` / `plugin demo`)
        │
        ▼
[第 3 层：双向任务级显式授权]
   当前任务的 `allowedPlugins` 包含该插件 ID（严格遵守 `TaskRestricted` 锁语义）
   且插件侧 `allowedTasks`（若有限定）同样放行该任务 ID
        │
        ▼
[第 4 层：单次调用运行时策略]
   • MCP 工具：仅允许 readOnly=true，`scopeArgs` 参数必须通过 Target Gate 与代理熔断检查
   • C2 桥接：只读查询按任务放行；`c2_task_execute` / `c2_task_stop` 每次调用都必须在
             交互终端弹出完整参数审批单由真人批准（任何自动模式一律拒绝！）
```

## 60 秒零配置体验：二进制内置的 6 个离线示例插件

每个 `pwnterm` 二进制内部都预置了 6 个完整的离线参考插件——无需克隆源码仓库、无需联网即可一键体验全部五种插件形态：

| 示例插件 ID | 类型 (`kind`) | 功能演示说明 | 外部依赖要求 |
| --- | --- | --- | --- |
| **`c2-mock`** | `c2-adapter` | 确定性纯内存 `pwnterm-c2/1` 演练适配器，支持演练会话查询、逐次审批卡片及 `mock:crash` / `mock:slow` / `mock:reject` 故障状态机。 | 无（零网络、纯离线）。 |
| **`c2-caldera`** | `c2-adapter` | MITRE Caldera REST API v2 官方参考适配器（对接 `/api/v2/agents`、abilities、operations；支持 `shell` 与 `ability` 两种下发模式）。 | `CALDERA_API_KEY`（默认白名单 `127.0.0.1:8888`，可按需改清单）。 |
| **`c2-sliver`** | `c2-adapter` | 在内存中校验真实 Sliver 操作员 `.cfg` 配置文件（绝不落盘或打印私钥/Token）并对接操作员自建的 HTTP/JSON Sliver 桥接服务。 | `SLIVER_CONFIG`（可选 `SLIVER_BRIDGE_URL`、`SLIVER_BRIDGE_TOKEN`）。 |
| **`mcp-cve-kb`** | `stdio-mcp` | 离线 CVE 知识库只读 MCP 适配器，暴露 `mcp__mcp-cve-kb__lookup-cve` 与 `search-cves`（同时演示未在清单声明的写工具如何被自动丢弃）。 | 无（零网络、内置子命令）。 |
| **`playbook-authz-review`** | `playbook` | 经审计的 IDOR/BOLA 权限边界排查战术包，授权后由 Agent 按 `plugin:playbook-authz-review` 按需加载。 | 无（纯只读战术内容包）。 |
| **`report-executive-brief`** | `report` | 纯占位符替换的安全高管简报模板，由操作员通过 `pwnterm plugin render` 渲染输出（零脚本执行）。 | 无（操作员 CLI 渲染）。 |

### 一条命令跑通体验 (`v3.5 plugin demo`)

```bash title="离线一键安装 + 本地临时签发 + 启用 + 授权任务"
# 1. 查看全部 6 个内置示例及其当前安装状态
pwnterm plugin examples

# 2. 一步完成安装、验签、启用并授权给任务 PWN-1
pwnterm plugin demo mcp-cve-kb --task PWN-1
pwnterm plugin demo c2-mock --task PWN-1

# 3. 查看插件权限摘要、签名指纹、暴露工具与任务授权状态
pwnterm plugin inspect c2-mock --task PWN-1
```

在绑定了 `PWN-1` 的交互式 TUI 会话内，同样支持斜杠命令与 `Tab` 补全：

```text title="TUI 内置 /plugin 快捷操作"
/plugin examples
/plugin demo mcp-cve-kb
/plugin list
/plugin inspect mcp-cve-kb
/plugin doctor c2-caldera
```

启用后直接用自然语言对 Agent 说：*“用 CVE 知识库插件查一下 CVE-2021-44228”* 或 *“列出 c2-mock 当前的会话”* 即可触发调用。

## 自定义包一键启用 (`plugin use`) 与排障神器 (`plugin doctor`)

- **`pwnterm plugin use <id|目录|zip|.pwnterm-plugin> --task PWN-1 [--dry-run]`**：自动识别目标形态，幂等串联“验签 → 安装（若是路径或单文件包）→ 全局启用 → 写入任务白名单”；加上 `--dry-run` 可在不改写任何文件的前提下完整预览执行计划。本地密钥环（`~/.pwnterm/plugin-keys/`）签发的包自动识别信任；外部协作者密钥签发的可执行包则强制要求显式传入 `--pubkey` 锚定信任。
- **`pwnterm plugin doctor <id> --task PWN-1`**：当插件未生效或报错时，逐项输出 `✓ / ✗ / ○` 体检清单（锁文件哈希、签名状态、启用状态、`TaskRestricted` 任务授权、OS 沙箱后端可用性、环境变量与代理锁冲突），**绝不回显任何环境变量密文**，并直接给出下一步修复命令。
