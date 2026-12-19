> Canonical HTML: https://pwnterm.sh/zh/docs/browser-workbench/ | Full index: https://pwnterm.sh/llms.txt

# 受控 Chrome 浏览器工作台

现代 Web 应用广泛采用前端路由、动态签名请求拦截器、短效 CSRF Token、OAuth2 PKCE 跳转以及硬件密钥 / 扫码 MFA 认证，纯命令行 HTTP 请求很难独立走通完整业务流；而如果在 Agent 里直接外挂第三方通用 Playwright/Puppeteer MCP，浏览器流量又会瞬间脱离你的授权范围与 SOCKS5 代理熔断保护。

PwnTerm 内置了**纯 Go 原生 Chrome DevTools Protocol（CDP）受控浏览器工作台**（`internal/browser`，基于 `chromedp`），与套接字范围网关、证据库、`/remote` 网页控制台以及远端免密钥 `pwnterm drone` 节点深度打通。

## 强制走范围网关的浏览器沙箱架构

每次调用 `browser(action="open")` 启动 Chrome / Chromium 时：

1. **全流量强制过网关（含本地回环防绕过）**：PwnTerm 为该会话启动绑定当前任务上下文的本地出口网关，并以独立 `0700` 配置目录拉起浏览器，显式注入 `--proxy-bypass-list=<-loopback>`——哪怕目标网页里的恶意 JS 试图 `fetch("http://127.0.0.1:...")`、请求云元数据 `169.254.169.254` 或通过 `302` 跳转到越界域名，都会被 PwnTerm 网关直接拦截且绝不渲染越界响应。
2. **会话级命名代理绑定**：`open` 时传入 `proxy_profile: "corp-exit"` 会为该浏览器创建专属代理监听；每次复用已有会话或发动作时都会重新校验该代理是否仍在任务白名单内。
3. **有界超时与抗老化选择器**：导航限时 `45s`、交互动作限时 `20s`。`snapshot` 在提取无障碍文本的同时输出可见可交互控件的选择器列表（`elements`）；遇到隐藏的旧版输入框会立即返回明确提示而非死等，当 `type` 省略选择器或遇到过期选择器时会自动回退到首个可见可编辑输入框（标记 `fallback: true`）。

## `browser` 工具 25+ 动作完整参考

`browser` 工具按需通过 `ToolSearch` 挂载（或通过高层子任务工具 `browser_agent` 自动驱动）：

| 动作分类 | 支持的 `action` | 行为细节与安全边界 |
| --- | --- | --- |
| **会话与持久化配置** | `open`、`close`、`profiles`、`profile_delete` | `open` 支持 `url`、`profile`（`[a-z0-9_-]{1,64}`，存于 `~/.pwnterm/browser-profiles/`，权限 `0700` 且防软链接逃逸，跨开关保留登录态）、`headed`（单次覆盖桌面有头显示）、`proxy_profile`、`dialog_auto_dismiss` 及远端 `node`/`via`。`profiles` 仅列名称与活跃状态（绝不回显 Cookie 值）；`profile_delete` 需操作员确认且拒绝删除使用中的配置。 |
| **导航与 DOM 观测** | `navigate`、`snapshot`、`dom`、`wait`、`scroll`、`screenshot` | `snapshot` 返回可见文本、交互控件列表与弹窗历史；`dom` 返回有界 HTML 片段辅助定位；`screenshot` 截取视口或长图并自动存为任务 `artifact` + `TrustTarget` 级 `screenshot` 证据。 |
| **页面交互与脚本** | `click`、`type`、`press`、`evaluate`、`dialog` | 支持点击、输入、特殊按键 `press`（`Enter`/`Tab`/`Escape`/`Backspace`/`Delete`/方向键）、执行受控页面 JS `evaluate`（RoE 归类为 `controlled_poc`），以及 `dialog` 弹窗自动关闭或单次确认输入。 |
| **多标签页管理** | `tabs`、`new_tab`、`switch_tab`、`close_tab` | 稳定标签页 ID（`tab-1`、`tab-2`…），支持跨标签切换截图与禁关最后一个标签保护。 |
| **存储与 `HttpOnly` Cookie** | `storage`、`cookies`、`cookie_set`、`cookie_delete` | `storage` 读取页面级 `localStorage`/`sessionStorage`；`cookies` 通过底层 CDP 导出/写入/删除最多 512 条 Cookie（**包含前端 JS 读不到的 `HttpOnly` 会话 Cookie**，且不在公开时间线回显密文），一键喂给 `upsert_identity` 供后续矩阵越权测试复用。 |
| **网络/控制台与文件传输** | `console`、`console_clear`、`har`、`har_clear`、`upload`、`download`、`downloads`、`download_wait` | 采集前端报错日志与脱敏 HAR 请求摘要；`upload` 经软链接校验与权限确认后注入文件控件（本地 ≤8 文件/64 MiB，远端 RPC ≤8 文件/8 MiB）；`download` 存入会话隔离目录并可自动登记为 `file` 证据。 |
| **人机协同批注** | `annotations` | 读取操作员在 `/remote` 网页画面上打下的最多 200 条可视化坐标批注（含归一化 `(x, y)` 坐标与页面标题快照）。 |

## 高层浏览器子 Agent 委派：`browser_agent`

面对多步复杂前端任务（例如 *“遍历后台设置页所有二级菜单，检查低权限账号能否触发导出按钮并截图留证”*），主 Agent 可直接调用 `browser_agent`：

- 自动拉起专门面向浏览器交互优化的子 Agent，完整继承父任务的 `RoE`、`ProxyProfile` 路由、模型配置与 SQLite 证据库。
- 支持传入 `start_url`、前台等待或 `background: true` 后台运行，以及直接在远端 `node` / `via` 跳板机上执行。

## Web 工作台实时画面、人工接管租约与本地录屏回放

开启 `/remote`（或 `pwnterm hub`）进入 **受控浏览器（Browser）** 视图，即可实现丝滑的人机接力：

1. **鉴权实时画面流（`~1 fps`，`Cache-Control: no-store`）**：实时展示本机与远端 Drone 节点上的受控浏览器视口画面、当前 URL 与标题。
2. **5 分钟独占人工接管租约（`Take Control` / `Release Control`）**：
   - 点击 **接管控制（Take Control）** 立即锁定 5 分钟操作员租约（`POST .../control`）。
   - 接管期间，你可在网页上直接鼠标点击画面坐标、输入文字、发送回车/Tab/方向键或滚动页面（`POST .../input`），轻松搞定图形验证码、扫码登录或硬件 MFA。
   - **硬互斥防抢鼠标**：只要操作员租约处于激活态，Agent 发起的一切页面操作与 `close` 请求都会被确定性拦截（返回租约占用提示），绝不会在你登录途中乱跳页面；租约到期或手动释放后自动交还 Agent。
3. **坐标打点批注与 500 事件隐私时间线**：
   - 在网页画面任意位置点击添加批注图钉，Agent 调用 `browser(action="annotations")` 即可精准理解你指出的可疑点。
   - 500 条动作时间线自动剥离所有输入的明文密码、Cookie 值与 `evaluate` 返回内容，仅保留安全摘要与关键截图缩略图。
4. **本地 300 帧录屏环形回放器**：
   - 本地活跃标签页默认通过 CDP `Page.startScreencast`（JPEG 质量 60，`≤1280×900`）录制进有界内存环（上限 `300 帧` / `5 分钟` / `20 MiB`，设 `PWNTERM_BROWSER_RECORDING=0` 可关闭）。
   - 支持网页端播放/暂停、逐帧步进，或点击任意时间线事件一键跳转到对应时刻画面。

## 远端跳板机受控浏览器与流量回传 (`TrafficBuffer`)

给 `browser(action="open")` 传入 `node: "dmz-pivot"` 即可在远端免密钥 Drone 节点上启动受控 Chrome，完整支持 `v3.1+` 动作对齐（按键、弹窗、控制台、HAR、8 MiB 内文件上传下载、按任务哈希隔离的持久化 Profile，以及网页端跨节点实时观看与人工接管）。单跳 Drone 浏览器网关捕获的明文 HTTP 报文会自动缓存在 128 条容量的 `TrafficBuffer` 中，随每次动作与会话关闭自动批量脱敏回传并持久化至主控机的 `platform.db`（`source = "remote_browser"`）。
