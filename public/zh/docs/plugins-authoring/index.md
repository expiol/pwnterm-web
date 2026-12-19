> Canonical HTML: https://pwnterm.sh/zh/docs/plugins-authoring/ | Full index: https://pwnterm.sh/llms.txt

# 开发、签名与打包自定义插件

每个 PwnTerm 插件都是一个由 **`pwnterm-plugin.json`**（`schemaVersion: 1`）唯一描述的不可变目录、`.zip` 归档或 `.pwnterm-plugin` 签名包。

## `pwnterm-plugin.json` Schema v1 严格规范

`ParseManifest` 解析器开启了最高等级结构校验：**拒绝任何未知字段（`DisallowUnknownFields`）、拒绝重复 JSON 键、拒绝尾部多余字节、严格限制体积与压缩率**（清单 ≤ 256 KiB、单文件 ≤ 8 MiB、整包 ≤ 32 MiB、文件数 ≤ 256、ZIP 压缩比 ≤ 200 倍，防 Zip Bomb / Zip Slip / 软链接逃逸），并逐文件比对 64 位小写十六进制 SHA-256。

- **`id` 命名语法**：`^[a-z0-9][a-z0-9-]{1,47}$`（全小写短横线连接，**严禁包含下划线 `_`**，从而保证 `mcp__<plugin-id>__<tool>` 双下划线命名空间永远无歧义；`bughunt-` 与 `pwnterm-` 为系统保留前缀）。
- **`kind` 五种类型**：`playbook` | `report` | `stdio-mcp` | `http-mcp` | `c2-adapter`。
- **`entrypoint.type` 三种入口**：`builtin` | `binary` | `http`（Schema v1 中**不存在**任意 Shell `command`/`args` 字段，从结构上杜绝命令拼接注入）。

### 完整清单示例（带内核沙箱的 `stdio-mcp` 二进制插件）

```json title="my-adapter/pwnterm-plugin.json"
{
  "schemaVersion": 1,
  "id": "corp-asset-kb",
  "version": "1.2.0",
  "name": "企业内网 CMDB 只读资产查询器",
  "description": "按授权域名只读检索企业资产责任人与业务线元数据",
  "license": "MIT",
  "kind": "stdio-mcp",
  "compat": {
    "pwnterm": ">=3.4.0 <4.0.0"
  },
  "capabilities": ["tools"],
  "entrypoint": {
    "type": "binary",
    "path": "bin/corp-asset-kb"
  },
  "permissions": {
    "spawn": true,
    "network": ["cmdb.corp.internal:443"],
    "secrets": ["env:CMDB_READ_TOKEN"],
    "pluginData": true
  },
  "tools": [
    {
      "name": "lookup-host",
      "description": "查询范围内主机的 CMDB 归属信息",
      "readOnly": true,
      "risk": "read",
      "scopeArgs": ["host"]
    }
  ],
  "files": {
    "bin/corp-asset-kb": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  }
}
```

> [!TIP]
> 编写插件时无需手动计算每个文件的 SHA-256，运行 `pwnterm plugin hash ./my-adapter` 即可一键打印精确摘要。

## 五类插件开发细则

### 1. `playbook` — 团队战术方法论包

- 包含 `SKILL.md` 及在 `files` 中显式列出的附属参考文档（仅允许读取 `manifest.files` 声明过的路径，严防越界读取）。
- 允许无签名安装（强制 `--sha256` 锁死摘要），永远不会自动污染全局提示词；仅在被操作员授权的任务中通过 `Skill` 工具以 `plugin:<id>` 按需加载。

### 2. `report` — 纯占位符安全报告模板包

- 支持 `markdown`（默认）、`html` 或 `json` 格式模板。
- **仅由操作员命令行 `pwnterm plugin render <id> --task PWN-1` 触发渲染**（Agent 无法调用），采用纯确定性占位符字符串替换——绝不执行 Go `text/template` 函数、外部脚本或动态文件包含。

### 3. `stdio-mcp` 与 4. `http-mcp` — 强隔离只读 MCP 适配器

插件 MCP 由独立的硬化启动器（`internal/plugin/mcplauncher`）托管：

- **强制只读白名单**：`manifest.tools` 中的每项工具都必须声明 `"readOnly": true` 与 `"risk": "read"`。运行期 MCP Server 返回的任何未在清单声明的工具都会被**静默丢弃**，绝不采信服务端自报的 `readOnlyHint`。
- **命名空间与污点围栏**：工具挂载名为 `mcp__<plugin-id>__<tool-name>`；单帧上限 `1 MiB`、结果上限 `256 KiB`、硬超时 `30s`、零自动重试、超时整组进程树强杀，且所有返回文本均包裹不可信目标数据围栏。
- **`scopeArgs` 范围与代理联动**：凡在 `scopeArgs` 中列出的参数（如 `["host", "url"]`），调用前都会强制校验参数类型、当前任务 `ScopePolicy`/RoE 以及通配符 Target Gate；当宿主全局代理熔断锁死或绑定了任务 `ProxyProfile` 时，带网络权限的插件将自动失败关闭以防绕过隧道。
- **`http-mcp` 传输限制**：仅允许 `https://`（或本机回环 `http://127.0.0.1`），目标 `host:port` 必须出现在 `permissions.network` 中，禁止跨主机重定向并锁定解析 IP 防 DNS 重绑定。

### 5. `c2-adapter` — `pwnterm-c2/1` 窄接口桥接协议

PwnTerm 本体**绝不打包任何木马载荷、Implant 或 C2 服务端**。`c2-adapter` 通过标准输入输出上的 **NDJSON JSON-RPC 2.0** 窄协议（`pwnterm-c2/1`）桥接操作员已合法部署的演练基础设施（如 Caldera、Sliver 桥接服务）：

- **固定 6 方法契约（禁止任意 RPC 透传）**：协议仅支持 `handshake`、`list_sessions`、`list_listeners`、`list_operations`、`task_execute`、`task_output`、`task_stop`，向模型仅暴露 `c2_list_*` / `c2_task_*` 6 个固定工具（且按 `manifest.c2.operations` 子集裁剪）。
- **不可绕过的逐次真人交互审批单**：`c2_task_execute` 与 `c2_task_stop` 每次调用都必须在交互式终端弹出包含 `插件ID / 版本 / 会话 / 目标主机 / 动作 / 完整命令与参数` 的审批卡片；`--yes`、`AutoApprove`、`bypassPermissions` 与无头 `-p` 模式**一律硬拒绝**。
- **幂等动作账本与真值隔离**：每次下发写入带唯一索引的 `c2_actions` 状态机（崩溃标为 `unknown_crash`，绝不自动重发以防命令重复执行）；命令输出仅记为 `TrustAgent` 产物，**绝不**自动晋升漏洞或篡改世界图拓扑。

## 内置 Ed25519 密钥生成、签名与单文件打包 (`v3.5`)

无需安装 OpenSSL 或 minisign，直接用 `pwnterm` 即可完成从生成密钥、打包 `.pwnterm-plugin` 到干跑校验的全流程：

```bash title="生成密钥、打包单文件签名插件并启用"
# 1. 生成操作员本地 Ed25519 签名密钥对（0600 存于 ~/.pwnterm/plugin-keys/）
pwnterm plugin keygen --name redteam-release

# 2. 签名并打包为自包含单文件 .pwnterm-plugin（内含清单 + 公钥 + 签名 + 包文件）
pwnterm plugin pack ./my-adapter --key redteam-release -o ./corp-asset-kb.pwnterm-plugin

#    （可选：也可对目录/ZIP 生成外部脱离签名 .sig：pwnterm plugin sign ./my-adapter --key redteam-release）

# 3. 先干跑预览检查计划，再一键完成校验、安装、启用与任务 PWN-1 授权
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1

# 4. 随时复核已安装插件与锁文件完整性
pwnterm plugin verify corp-asset-kb
```
