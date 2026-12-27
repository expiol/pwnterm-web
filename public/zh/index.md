# PwnTerm — 终端里的红队 Agent

> 默认极简、按需生长：持久 SQLite 攻防记忆，管住代理与边界，每条结论都经确定性验证器实证。

- 版本: 3.7.0
- 平台: macOS, Linux, Windows
- 许可与价格: MIT 许可，免费开源。零遥测，默认零监听端口。
- 原始页面: https://pwnterm.sh/zh/
- 技术文档: https://pwnterm.sh/zh/docs/

## 安装

```sh
# macOS / Linux
curl -fsSL https://pwnterm.sh/install.sh | sh
# Windows（PowerShell）
irm https://pwnterm.sh/install.ps1 | iex
# Homebrew
brew tap expiol/tap && brew install pwnterm
# npm
npm install -g pwnterm
# Go
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

然后运行 `pwnterm`。

## 核心能力

- **攻防记忆**: 资产、凭证、死路与 FTS5 `trigram` 报文存入本地 `platform.db`（Schema v21），压缩不丢，中断随时续跑。
- **按需生长**: 默认仅常驻 15 个核心工具；通过 `ToolSearch` 按需挂载 80 个安全原语，自动探活 40 个红队 CLI，缺工具或插件时弹真人 `[y/N]` 审批安装。
- **真值证据**: 7 大在线验证器（`bola-diff`、`bfla-write`、`unauth-exposure`、`auth-boundary`、`oast-callback`、`boolean-diff`、`timing-diff`）+ `pwnterm review` 对抗复核 + 免凭证证据胶囊。
- **免 MITM 浏览器**: 走范围网关的受控 Chrome 无需自签 CA 即可通过 CDP 直接将 HTTPS 明文流量入库，支持一键同步登录态与 Web 人工接管。
- **代理熔断**: 套接字层拦截越界与范围漂移；代理掉线立刻断网锁死，支持 `--readonly` 物理只读与 `--disallow-tools`。
- **沙箱与免密钥多机**: 签名插件隔离于 Seatbelt / `bubblewrap` 沙箱；开启 `/remote` 零密钥下放统管远端跳板机。

## 与编程 Agent 的区别

| | 通用编程 Agent | PwnTerm |
|---|---|---|
| 记忆 | 代码修改，压缩易丢资产 | SQLite v21 攻击图谱 + FTS5 流量检索 |
| 工具挂载 | 全量塞满上下文 | 15 常驻核心 + 80 内置原语 + 40 CLI 探活审批 |
| 越权与探测 | 手写 curl 循环 | 多身份矩阵 + 竞态/签名变异/WS/OAST/ID 流图 |
| 浏览器 | 外挂 MCP 脱离代理管控 | 走范围网关的受控 Chrome + 零 MITM HTTPS 入库 |
| 边界与出口 | 环境变量，断连易漏真 IP | 目标门禁 + 范围漂移检测 + 代理断连熔断 |
| 交付证据 | Git Diff 与口头结论 | 7 大在线验证器 + `pwnterm review` + 证据胶囊 |

## 模型

DeepSeek, Claude, OpenAI, Gemini, Ollama, vLLM, OpenRouter, Groq, Mistral, Bedrock, 通义千问, 智谱 GLM, 任意 OpenAI 兼容网关.

## 常见问题

### 和 Claude Code、Codex、Pi 等编程 Agent 有什么本质区别？

编程 Agent 围绕文件编辑和 Git Diff 设计，压缩后易丢资产与死路。PwnTerm 把主机、接口、多角色凭证、假设与 FTS5 报文持久存入本地 SQLite（Schema v21），跨轮次全程保留。

### 编程 Agent 也能跑扫描器或 curl，PwnTerm 强在哪？

PwnTerm 默认仅常驻 15 个核心工具省上下文，按需挂载并发竞态（`http_race_probe`）、签名变异（`request_mutator`）、WS/OAST、ID 流图等 80 个安全原语；自动探活 40 个红队 CLI 并把输出蒸馏入图，再用 7 大在线验证器与 `pwnterm review` 剔除软 200 误报。

### 怎么防止测试越界或代理断连漏出真实 IP？

PwnTerm 在套接字层接管出口网关：强制执行版本化 RoE、Target Gate 与范围漂移告警；一旦锁定的 SOCKS5/HTTP 代理掉线，立即切断连接并锁死直连出口，还支持 `--readonly` 物理只读模式。

### 默认会监听端口、上传遥测或绑定单一模型厂商吗？

不会。默认零监听端口、零遥测，纯本地运行；支持 DeepSeek、Claude、OpenAI、Gemini、本地 Ollama/vLLM 及任意兼容网关等 20+ 服务商，按需开启 `/remote` 即可零密钥统管多机跳板。

## 链接

- [技术文档](https://pwnterm.sh/zh/docs/)（[Markdown 版](https://pwnterm.sh/zh/docs/index.md)）
- [GitHub 仓库](https://github.com/expiol/pwnterm)
- [版本下载](https://github.com/expiol/pwnterm/releases)
- [更新日志](https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md)
- [Website (English)](https://pwnterm.sh/)
- [llms.txt](https://pwnterm.sh/llms.txt)

请只在获得授权的目标上使用。
