# PwnTerm — 终端里的红队 Agent

> 记住整场测试的资产与凭证，管住代理与边界，每条结论都带真实证据。

- 版本: 3.5.1
- 平台: macOS, Linux, Windows
- 许可与价格: MIT 许可，免费开源。无需注册账号，默认不发送遥测。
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

- **攻防记忆**: 资产、凭证与死路全程保留，长对话压缩不丢，中断随时续跑。
- **越权与浏览器**: 一次对比多身份接口权限，也能驱动受控 Chrome 跑通现代 Web 流程。
- **真值证据**: 在线确定性验证器复核漏洞，封存报文与一键重放的证据胶囊。
- **代理熔断**: 命名代理配置拦截越界目标；代理一旦掉线立刻断网锁死，不漏真 IP。
- **沙箱插件**: 真实 C2（Caldera/Sliver）、只读 MCP 与 playbook；操作员审批安装、0600 密钥仓与 Seatbelt / bubblewrap 系统沙箱。
- **免密钥多机**: 需要时打开 `/remote`，零模型密钥下放统管本机与远端跳板机。

## 与编程 Agent 的区别

| | 通用编程 Agent | PwnTerm |
|---|---|---|
| 记忆 | 代码修改，压缩易丢资产 | 持久攻击图谱 + 断点恢复 |
| 终端会话 | 单次临时子进程 | 持久 PTY/tmux + 受控 Chrome 浏览器 |
| 越权验证 | 手写 curl 循环 | 多身份回放矩阵 + 11 套战术 Playbook |
| 边界与出口 | 环境变量，断连易漏真 IP | 目标门禁 + 命名代理断连熔断 |
| 交付证据 | Git Diff 与口头结论 | 确定性在线验证器 + 可重放证据胶囊 |
| 插件扩展 | 无隔离宿主脚本 | Ed25519 签名包 + OS 内核级沙箱 |

## 模型

DeepSeek, Claude, OpenAI, Gemini, Ollama, vLLM, OpenRouter, Groq, Mistral, Bedrock, 通义千问, 智谱 GLM, 任意 OpenAI 兼容网关.

## 常见问题

### 和 Claude Code、Codex、Pi 等编程 Agent 有什么本质区别？

编程 Agent 围绕文件编辑和 Git Diff 设计，长对话压缩后容易丢失已探测过的资产与死路。PwnTerm 把主机、接口、多角色凭证、假设、门禁反证与请求证据持久保存在本地，跨轮次全程保留。

### 编程 Agent 也能在 Bash 里跑 nuclei、httpx 或 curl，差别在哪？

直接跑扫描器会被成千上万行输出刷爆上下文，手写 curl 循环也容易漏掉细微权限差异。PwnTerm 会自动把 subfinder、httpx、naabu、nuclei 输出蒸馏成结构化资产（原始结果归档冷存储），支持一次调用完成 `admin`、普通用户与未登录态的越权对比，并通过确定性在线验证器复核真漏洞。

### 相比普通 CLI，怎么防止测试越界或代理断连漏出真实 IP？

普通 Agent 靠环境变量配代理，子进程常绕过或断连回退直连。PwnTerm 在套接字层与系统沙箱层接管出口网关：越界目标直接拦截；一旦锁定的 SOCKS5/HTTP 代理断开，立即掐断活动连接并锁死直连出口。

### 默认会监听端口、上传遥测或绑定单一模型厂商吗？

不会。默认零监听端口、零遥测，纯本地运行；支持 DeepSeek、Claude、OpenAI、Gemini、本地 Ollama/vLLM 及任意兼容网关等 20+ 服务商。涉及多台攻击机或内网跳板时，也可按需开启 `/remote` 在一个页面统管免密钥边缘节点。

## 链接

- [技术文档](https://pwnterm.sh/zh/docs/)（[Markdown 版](https://pwnterm.sh/zh/docs/index.md)）
- [GitHub 仓库](https://github.com/expiol/pwnterm)
- [版本下载](https://github.com/expiol/pwnterm/releases)
- [更新日志](https://github.com/expiol/pwnterm/blob/main/CHANGELOG.md)
- [Website (English)](https://pwnterm.sh/)
- [llms.txt](https://pwnterm.sh/llms.txt)

请只在获得授权的目标上使用。
