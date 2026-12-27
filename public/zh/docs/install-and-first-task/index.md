> Canonical HTML: https://pwnterm.sh/zh/docs/install-and-first-task/ | Full index: https://pwnterm.sh/llms.txt

# 安装与第一场评估任务

PwnTerm 编译为零外部依赖的单个静态 Go 二进制文件（`CGO_ENABLED=0`），单文件集成交互 TUI、WAL SQLite 图谱、套接字范围与代理网关、7 大在线验证器、Go CDP 浏览器引擎、`/remote` 控制台、`hub`/`drone` 集群协议及 40 个红队 CLI 适配器目录。

## 运行环境要求

| 操作系统 | 架构 | 可选宿主机组件 |
| --- | --- | --- |
| **macOS** (`13+`) | `arm64`、`amd64` | Chrome / Chromium（供 `browser` 使用）；系统自带 `/usr/bin/sandbox-exec` 支撑二进制插件沙箱 |
| **Linux** | `amd64`、`arm64` | Chrome / Chromium；`bubblewrap` (`bwrap`，二进制插件沙箱必需)；可选 `tmux` 持久会话后端 |
| **Windows** (`10/11`) | `amd64`、`arm64` | Chrome / Edge Chromium；因无内核沙箱，第三方 `binary` 插件默认失败关闭（内置/内容/HTTP 插件正常） |

## 安装与环境自检

```bash title="macOS / Linux / Homebrew / npm / Go"
# 官方 SHA-256 校验脚本（macOS / Linux 推荐）
curl -fsSL https://pwnterm.sh/install.sh | sh

# Homebrew / npm / Go 源码编译（Go 1.26+）
brew tap expiol/tap && brew install pwnterm
npm install -g pwnterm
go install github.com/expiol/pwnterm/cmd/pwnterm@latest

# 环境、Chrome、PATH 安全工具与内核沙箱体检
pwnterm doctor
```

```powershell title="Windows PowerShell（自动校验 checksums.txt 并写入用户 PATH）"
irm https://pwnterm.sh/install.ps1 | iex
pwnterm version
```

## 首次启动引导：锁代理、选模型

运行 `pwnterm` 进入交互界面。若 `~/.pwnterm/config.json` 尚未配置，将自动打开首次向导：

1. **可选预置代理（`⇄ Configure proxy`）**：在拉取 `/v1/models` 第一包前即可锁定 `socks5://` 或 `http://` 断连熔断代理。
2. **接入 20+ 模型服务商**：内置 DeepSeek、Claude、OpenAI、Gemini、OpenRouter、Groq、Mistral、通义千问、智谱 GLM、Kimi、硅基流动、Bedrock、Vertex、Ollama/vLLM 及任意兼容网关，自动按模型元数据识别真实上下文窗口（如 1M tokens）。

```bash title="无头环境一键配置（权限自动锁定 0600）"
pwnterm config set --provider deepseek --model deepseek-chat --api-key "$DEEPSEEK_API_KEY"
```

## 实战演练：三步跑通首场授权测试

### 第一步：自然语言定界、导入规范与身份

直接在输入框发送目标、禁测路径与多角色凭证：

```text title="交互式输入"
对 https://api.staging.acme.test 做多租户越权与未授权接口审计，严禁触碰 /api/v1/admin/purge。
测试凭证：
- tenant_a_owner: Bearer eyJhbGciOi...
- tenant_b_member: Bearer eyJhbGciOi...
先导入 https://api.staging.acme.test/openapi.json，重点排查账单与密钥接口。
```

PwnTerm 自动创建任务 `PWN-1`、写入范围与排除规则、将凭证存入 `0600` 保护的 `identities` 表，并通过 `sync_recon` 解析 OpenAPI 初始化 `接口 × 角色` 覆盖率账本。若后续探测缺少外部扫描器（如 `ffuf`、`nuclei`），Agent 会通过 `tool_install` 提议并弹出真人 `[y/N]` 审批卡按需安装。

### 第二步：矩阵对比与在线验证器晋升真值

1. Agent 通过 `ToolSearch` 按需挂载 `traffic_replay_matrix`、`id_flow_graph` 与 `run_oracle`，并触发 `bughunt-bola` 手册。
2. 单次调用并发对比 `tenant_a_owner`、`tenant_b_member` 与 `unauth` 对 `/api/v1/tenants/42/keys` 的响应差异，发现跨租户 `200 OK` 后先调用 `report_finding` 记为 **`candidate`（候选）**。
3. 调用 `run_oracle(oracle="bola-diff", ...)` 实时重放基线、越权、未登录对照及 `nc-<16hex>` 随机路径负对照，排除 SPA 软 200 误报，签发 `oracle:bola-diff:v1` 收据将漏洞晋升为 **`verified`**。

### 第三步：对抗复核与导出交付物

```bash title="TUI 斜杠命令或 CLI 导出"
# 交互式 TUI 内：
/finding list
/report markdown technical
/report zip

# 命令行离线对抗复核、导出胶囊与离线验签包：
pwnterm review --task PWN-1
pwnterm proof export --finding <finding-id> -o pwn1-bola.capsule.json
pwnterm report bundle --task PWN-1 -o pwn1-evidence.zip && pwnterm verify-bundle pwn1-evidence.zip
```

## 断点恢复与安全升级

- **无损断点续跑**：每轮响应与工具结果均连同 CNY/USD 费用落盘安全检查点；中断后执行 `pwnterm resume --last`（或 `/resume last`）精确续跑，不重放带副作用的变更调用。
- **遵循代理的 SHA-256 升级**：执行 `/update` 或 `pwnterm update`，更新器严格沿当前锁定代理或任务 `DefaultProxyProfile` 下载并校验 `checksums.txt`。
