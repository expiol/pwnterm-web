> Canonical HTML: https://pwnterm.sh/zh/docs/plugins-authoring/ | Full index: https://pwnterm.sh/llms.txt

# 开发、签名与打包自定义插件

每个 PwnTerm 插件均由 **`pwnterm-plugin.json`**（`schemaVersion: 1`）唯一描述，形态可为本地目录、`.zip` 或自包含 `.pwnterm-plugin` 单文件签名包。内置插件使用与密钥仓管理见 [插件平台架构与配置](/zh/docs/plugins-overview/)。

## `pwnterm-plugin.json` Schema v1 硬约束

清单解析器强制拒绝未知字段、重复键与超限压缩包（清单 ≤256 KiB、单文件 ≤8 MiB、整包 ≤32 MiB、文件 ≤256 个、压缩比 ≤200×，防 Zip Bomb / Zip Slip / 软链接逃逸），并逐文件校验 SHA-256（可用 `pwnterm plugin hash ./my-adapter` 自动生成）：

- **`id` 语法**：`^[a-z0-9][a-z0-9-]{1,47}$`（**严禁下划线 `_`**，确保 `mcp__<plugin-id>__<tool>` 命名空间无歧义；`bughunt-` 与 `pwnterm-` 为系统保留前缀）。
- **`kind` 类型**：`playbook` | `report` | `stdio-mcp` | `http-mcp` | `c2-adapter`。
- **`entrypoint.type`**：`builtin` | `binary` | `http`（无任意 Shell `command`/`args` 字段，从结构上根除命令拼接注入）。

```json title="my-adapter/pwnterm-plugin.json（沙箱二进制 stdio-mcp 示例）"
{
  "schemaVersion": 1,
  "id": "corp-asset-kb",
  "version": "1.2.0",
  "name": "企业 CMDB 只读查询器",
  "description": "按授权域名只读查询资产归属元数据",
  "license": "MIT",
  "kind": "stdio-mcp",
  "compat": {"pwnterm": ">=3.4.0 <4.0.0"},
  "capabilities": ["tools"],
  "entrypoint": {"type": "binary", "path": "bin/corp-asset-kb"},
  "permissions": {
    "spawn": true,
    "network": ["cmdb.corp.internal:443"],
    "secrets": ["env:CMDB_READ_TOKEN"],
    "pluginData": true
  },
  "tools": [
    {"name": "lookup-host", "description": "查询主机归属", "readOnly": true, "risk": "read", "scopeArgs": ["host"]}
  ],
  "files": {
    "bin/corp-asset-kb": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
  }
}
```

## 五类插件开发边界

1. **`playbook`**：含 `SKILL.md` 及在 `files` 显式登记的附属文档（严禁越界读取未登记文件）；仅在已授权任务中按 `plugin:<id>` 按需挂载。
2. **`report`**：`markdown` / `html` / `json` 纯确定性占位符替换模板，**仅限操作员 `pwnterm plugin render <id> --task PWN-1` 调用**，零模板函数或脚本执行。
3. **`stdio-mcp` & `http-mcp`**：所有工具必须声明 `"readOnly": true` 与 `"risk": "read"`（未声明工具静默丢弃，忽略服务端自报 `readOnlyHint`）；单帧 ≤1 MiB、结果 ≤256 KiB、超时 `30s` 整组强杀且包裹不可信污点围栏；`scopeArgs` 参数强制过 RoE / Target Gate 预检；`http-mcp` 仅限 HTTPS（或回环 HTTP）、锁定 `permissions.network` 并禁止声明 `env:` 密钥。
4. **`c2-adapter`（`pwnterm-c2/1`）**：基于 stdio 的 NDJSON JSON-RPC 2.0 窄协议，仅支持 `handshake`、`list_sessions`、`list_listeners`、`list_operations`、`task_execute`、`task_output`、`task_stop` 六个固定方法（映射为 `c2_list_*` / `c2_task_*` 工具，禁止任意 RPC 透传）。`execute`/`stop` 每次强制交互终端真人审批，动作写入幂等 `c2_actions` 表（崩溃标 `unknown_crash` 零自动重发），回显仅记为 `TrustAgent` 产物。

## 内置 Ed25519 签名、打包与启用工作流

```bash title="生成密钥、打包 .pwnterm-plugin 并授权任务"
# 1. 生成本地 0600 Ed25519 签名密钥对（存于 ~/.pwnterm/plugin-keys/）
pwnterm plugin keygen --name redteam-release

# 2. 打包为自包含单文件 .pwnterm-plugin（或用 plugin sign 生成脱离签名 .sig）
pwnterm plugin pack ./my-adapter --key redteam-release --out ./corp-asset-kb.pwnterm-plugin

# 3. 干跑预览后一键校验、安装、启用并授权给任务 PWN-1
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1 --dry-run
pwnterm plugin use ./corp-asset-kb.pwnterm-plugin --task PWN-1
pwnterm plugin verify corp-asset-kb
```
