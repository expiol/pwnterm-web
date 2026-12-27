> Canonical HTML: https://pwnterm.sh/zh/docs/browser-workbench/ | Full index: https://pwnterm.sh/llms.txt

# 受控 Chrome 浏览器工作台

现代单页应用依赖动态签名、OAuth2 PKCE 与硬件 MFA，纯命令行发包难以走通；而外挂通用 Playwright MCP 又会让流量脱离范围门禁与 SOCKS5 熔断。PwnTerm 内置**纯 Go 原生 CDP 受控浏览器工作台**（`internal/browser`），与出口网关、SQLite 流量库、`/remote` 控制台及远端 `drone` 深度融合。

## 强制范围网关与零 MITM HTTPS 明文入库

1. **全流量过网关（防回环绕过）**：`browser(action="open")` 为会话拉起绑定当前任务 RoE 与 `ProxyProfile` 的专属网关，并注入 `--proxy-bypass-list=<-loopback>`——无论恶意页面 JS 请求 `127.0.0.1`、`169.254.169.254` 还是 `302` 跳往越界域名，一律被网关阻断。
2. **零 MITM CDP HTTPS 明文流量自动入库（`v3.7.0`）**：无需安装自签 CA 证书或开启 TLS 中间人解密，受控 Chrome 直接通过 CDP 网络域与 `ExtraInfo` 采集**范围内**全部 HTTP/HTTPS 明文请求、响应正文及真实线头（Wire Headers），自动写入 `platform.db`（`traffic` + FTS5 `trigram` `traffic_fts` + CAS 大载荷冷分流；任务范围为空时默认失败关闭不误采）。
3. **有界超时与容错交互**：导航限时 `45s`、交互限时 `20s`；`snapshot` 直接输出可见可交互控件选择器列表（`elements`），`type` 遇到过期选择器时自动安全回退至首个可见输入框。

## `browser` 核心动作与 `identity_session` 会话同步

| 分类 | 支持动作 / 工具 | 关键能力与安全边界 |
| --- | --- | --- |
| **会话与持久化配置** | `open`、`close`、`profiles`、`profile_delete` | `profile`（存于 `~/.pwnterm/browser-profiles/`，`0700` 防软链接逃逸）跨会话保留登录态；支持 `headed`、`proxy_profile` 及远端 `node`/`via`。`profiles` 绝不回显 Cookie 明文。 |
| **观测、交互与标签** | `navigate`、`snapshot`、`dom`、`wait`、`scroll`、`screenshot`、`click`、`type`、`press`、`evaluate`、`dialog`、`tabs`、`new_tab`、`switch_tab`、`close_tab` | `screenshot` 自动存为 `TrustTarget` 级证据；`press` 支持功能键与方向键；`evaluate` 归类为受 RoE 约束的 `controlled_poc`。 |
| **Cookie 与角色同步** | `storage`、`cookies`、`cookie_set`、`cookie_delete` + **`identity_session`** | CDP 直接读写 `HttpOnly` Cookie；调用 `identity_session(action="sync_from_browser")` 按 **RFC-6265 域名/主机/路径隔离规则**安全同步至 `identities` 角色，并支持金丝雀探活与续期宏。 |
| **日志、文件与批注** | `console`、`har`、`upload`、`download`、`downloads`、`download_wait`、`annotations` | 采集前端报错与脱敏 HAR；受控上传/下载（远端 RPC ≤8 文件/8 MiB，下载可自动登记为 `file` 证据）；读取 `/remote` 网页端最多 200 条坐标批注。 |
| **高层浏览器委派** | `browser_agent` | 派生专职浏览器子 Agent，完整继承父任务 RoE、`ProxyProfile`、模型与证据库，支持 `background: true` 及远端 `node`/`via`。 |

## `/remote` 人工接管租约、录屏回放与远端 Drone 浏览器

在 `/remote`（或 `pwnterm hub`）打开 **Browser** 视图即可人机接力：

- **5 分钟独占人工接管（`Take Control`）**：点击即锁定 5 分钟操作员租约，可在网页实时画面（`~1 fps`）直接点击、输入与滚动以完成验证码或硬件 MFA；**租约激活期间硬互斥拦截 Agent 一切页面操作与 `close`**，释放或到期后无缝交还 Agent。
- **坐标批注、500 事件隐私时间线与 300 帧录屏环**：画面打点批注供 Agent 读取；时间线自动剥离输入密码与 Cookie 值；本地活跃标签页默认录制 `300 帧 / 5 分钟 / 20 MiB` JPEG 内存环（`PWNTERM_BROWSER_RECORDING=0` 可关），支持事件一键跳帧回放。
- **远端跳板机浏览器（`node="dmz-pivot"`）**：在免密钥 Drone 上完整对齐交互、弹窗、HAR、文件传输与按任务哈希隔离的持久化 Profile，单跳明文 HTTP 流量经 128 条 `TrafficBuffer` 批量脱敏回传主控入库（`source="remote_browser"`）。
