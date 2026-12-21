> Canonical HTML: https://pwnterm.sh/zh/docs/install-and-first-task/ | Full index: https://pwnterm.sh/llms.txt

# 安装与第一场评估任务

PwnTerm 编译为零外部运行时依赖的单个静态 Go 二进制文件（`CGO_ENABLED=0`），单个可执行文件内完整集成了交互式终端 TUI、纯 Go SQLite 引擎、套接字范围与代理网关、确定性 HTTP 验证器、CDP 受控浏览器引擎、`/remote` Web 工作台、`hub`/`drone` 集群协议以及内置第一方插件目录（真实 Caldera/Sliver C2 配置、只读 MCP、playbook/report 包）——无需预先安装 Python、Node.js 或任何外部数据库服务。

## 运行环境要求

| 操作系统 | 支持架构 | 可选宿主机组件 |
| --- | --- | --- |
| **macOS** (`13+`) | `arm64` (Apple Silicon)、`amd64` | Chrome / Chromium（供 `browser` 受控浏览器使用）；系统自带 `/usr/bin/sandbox-exec` 支持二进制插件沙箱 |
| **Linux** | `amd64`、`arm64` | Chrome / Chromium（供 `browser` 使用）；运行第三方二进制插件需安装 `bubblewrap` (`bwrap`)；可选安装 `tmux` 作为可分离持久终端后端 |
| **Windows** (`10/11`) | `amd64`、`arm64` | Chrome / Edge Chromium（供 `browser` 使用）；注：因无 Seatbelt/bwrap 内核沙箱，第三方 `entrypoint.type=binary` 插件在 Windows 上默认失败关闭（内置/内容/HTTP 插件不受影响） |

## 五种安装方式

### 1. 官方校验脚本一键安装（macOS / Linux — 推荐）

安装脚本自动识别系统与 CPU 架构，通过 HTTPS 拉取对应发行包与 `checksums.txt`，在解压前严格校验 SHA-256 摘要，并安装至 `~/.local/bin`（或可写的 `/usr/local/bin`）：

```bash title="macOS / Linux"
curl -fsSL https://pwnterm.sh/install.sh | sh
pwnterm version
```

### 2. PowerShell 校验脚本一键安装（Windows）

Windows 安装脚本通过 `Get-FileHash -Algorithm SHA256` 比对官方 `checksums.txt`，将 `pwnterm.exe` 部署到 `%LOCALAPPDATA%\Programs\pwnterm\bin` 并自动写入当前用户 `PATH`：

```powershell title="Windows PowerShell"
irm https://pwnterm.sh/install.ps1 | iex
pwnterm version
```

### 3. Homebrew、npm 或 Go 源码编译

```bash title="包管理器与源码编译"
# Homebrew (macOS & Linux)
brew tap expiol/tap && brew install pwnterm

# npm 全局安装
npm install -g pwnterm

# Go 源码编译安装（需 Go 1.26+）
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

### 4. 环境自检 (`pwnterm doctor`)

安装完成后可随时执行 `pwnterm doctor`（或在 TUI 内输入 `/doctor`），逐项检查配置文件权限、SQLite WAL 状态、本机可用安全工具、Chrome 路径及系统内核沙箱就绪度：

```bash
pwnterm doctor
```

## 首次启动引导：先锁代理，再选模型

在终端直接输入 `pwnterm` 即可启动交互界面：

```bash
pwnterm
```

当检测到 `~/.pwnterm/config.json` 尚未配置模型时，会自动进入首次引导页：

1. **可选预置出口代理（`⇄ Configure proxy`）**：若当前环境需走代理访问外网，或希望从拉取模型列表（`/v1/models`）的第一包起就锁定 SOCKS5/HTTP 隧道（如 `socks5://127.0.0.1:7890` 或 `http://127.0.0.1:8080`），可先选此项一键测试连通性并挂载断连熔断代理。
2. **选择任意大模型服务商**：内置 DeepSeek、Anthropic Claude、OpenAI、Google Gemini、OpenRouter、Groq、Mistral、通义千问（Qwen）、智谱 GLM、Kimi、硅基流动、Bedrock、Vertex、本地 Ollama / vLLM / LM Studio 等 20+ 服务商模板，也支持填入任意 **自定义 OpenAI 兼容网关** 自动拉取远端模型列表。
3. **自动识别真实上下文窗口**：PwnTerm 根据所选模型的元数据自动适配原生上下文容量（例如 1M 上下文模型自动启用 `1,048,576` tokens，无需被固定的 `128k` 旧上限束缚）。

> [!TIP]
> 在无头服务器或自动化脚本中，也可通过 CLI 直接写入配置（文件权限自动锁定 `0600`）：
> `pwnterm config set --provider deepseek --model deepseek-chat --api-key "$DEEPSEEK_API_KEY"`

## 实战演练：跑通第一场授权评估

你完全不需要背诵复杂的子命令参数——启动 `pwnterm` 后直接用自然语言交代目标、禁测路径和测试账号即可。

### 第一步：用自然语言划定范围、禁区与多角色凭证

在输入框直接发送：

```text title="交互式对话输入"
对 https://api.staging.acme.test 做多租户越权与未授权接口审计。
注意 /api/v1/admin/purge 严禁触碰。
给你两组测试凭证：
- tenant_a_owner: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6...
- tenant_b_member: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6...
先导入 https://api.staging.acme.test/openapi.json，重点排查账单与密钥相关接口。
```

PwnTerm 会在后台完成结构化建档（涉及安全策略变更时弹出确认卡片）：

- 创建并绑定任务 `PWN-1`，写入允许范围 `api.staging.acme.test` 与硬排除路径 `api.staging.acme.test/api/v1/admin/purge`。
- 将 `tenant_a_owner` 与 `tenant_b_member` 存入本地 `0600` 保护的 `identities` 角色表（后续日志与导出包自动脱敏原始 Token）。
- 调用 `sync_recon` 解析 `openapi.json`，把全部接口路由模板写入 `assets` 资产表，并初始化 `接口 × 角色` 覆盖率矩阵。

### 第二步：多身份矩阵回放与在线验证器晋升真值

整个排查过程不再依赖脆弱的手写 `curl` 循环：

1. Agent 按需挂载内置 `bughunt-bola` 战术 Playbook。
2. 调用 `traffic_replay_matrix` 在单次工具调用内完成 `tenant_a_owner`、`tenant_b_member` 与 `unauth` 三种身份对 `/api/v1/tenants/42/keys` 的重放对比。
3. 观察到跨租户 `200 OK` 响应后，先调用 `report_finding` 记录为 **候选线索（`candidate`）**。
4. 紧接着调用 `run_oracle(oracle="bola-diff", ...)` 进行确定性在线复核：Go 验证器实时向目标发送所有者基线请求、攻击者越权请求、未登录对照请求，以及随机路径负对照请求（如 `/api/v1/tenants/nc-9f41c08a2b1e7d04/keys`），彻底排除前端 SPA 软 200 兜底页干扰。
5. 全部断言通过后，服务端写入 `oracle:bola-diff:v1` 可信收据，将该候选正式晋升为 **`verified`（已确认漏洞）**。

### 第三步：审阅成果、导出证据包与回归胶囊

在 TUI 内或命令行一键导出交付物：

```bash title="查看结果与导出交付物"
# 在交互式 TUI 内：
/finding list
/board
/report markdown technical
/report zip

# 或在终端命令行下：
pwnterm finding list --task PWN-1
pwnterm proof export --finding <finding-id> -o pwn1-bola.capsule.json
pwnterm report bundle --task PWN-1 -o pwn1-evidence.zip
pwnterm verify-bundle pwn1-evidence.zip
```

## 断点恢复 (`pwnterm resume`) 与在线安全升级 (`/update`)

- **崩溃与断网无损续跑**：每一轮模型响应与工具结果都会连同 Token 用量及 CNY/USD 累计花费写入 SQLite 安全检查点。终端意外关闭或 SSH 断线后，执行 `pwnterm resume --last`（或 `/resume last`）即可从最后一个安全点精确续跑，绝不重复执行具有副作用的变更调用。
- **遵循代理规则的 SHA-256 升级**：在 TUI 内执行 `/update`（或命令行 `pwnterm update`），更新器会严格遵循当前会话锁定的代理或任务 `DefaultProxyProfile` 拉取新版本与 `checksums.txt`，完成 SHA-256 校验替换后提示重启。
