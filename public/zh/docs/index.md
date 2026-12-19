# PwnTerm v3.5.0 技术架构与操作文档

> PwnTerm 完整技术手册：持久 SQLite 攻防世界图、套接字级范围门禁与多代理熔断、确定性在线真值验证器（Oracles）、受控 Chrome 浏览器工作台、免密钥多机集群，以及带 OS 内核沙箱的签名插件平台。

- 版本: 3.5.0
- 原始页面: https://pwnterm.sh/zh/docs/
- English version: https://pwnterm.sh/docs/
- 代码仓库: https://github.com/expiol/pwnterm

## 01. 快速开始与命令参考 {#quickstart}

PwnTerm 编译为零外部依赖的单个静态 Go 二进制文件（`CGO_ENABLED=0`），支持 macOS、Linux 与 Windows。

```sh
# macOS / Linux
curl -fsSL https://pwnterm.sh/install.sh | sh

# Windows（PowerShell）
irm https://pwnterm.sh/install.ps1 | iex

# Homebrew / npm / Go
brew tap expiol/tap && brew install pwnterm
npm install -g pwnterm
go install github.com/expiol/pwnterm/cmd/pwnterm@latest
```

终端输入 `pwnterm` 即可进入交互界面。常用子命令与斜杠命令：

- `pwnterm` / `pwnterm resume` — 启动交互式终端或从检查点恢复任务（`--task PWN-1`）。
- `pwnterm run --prompt "..."` — 无头自动化模式（支持 `--output-format json|stream-json`、`--scope`、`--proxy`）。
- `pwnterm verify --capsule <dir|zip>` — 离线校验漏洞证据胶囊哈希完整性（加 `--replay` 可向在线目标重放复核）。
- `pwnterm plugin <subcmd>` — 插件全生命周期管理（`examples`、`demo`、`use`、`init`、`doctor`、`pack`、`keygen`、`trust`、`lock`）。
- `pwnterm drone` / `pwnterm hub` — 启动免密钥边缘执行节点或 TLS 1.3 多机控制中心。
- `/model`、`/proxy`、`/browser`、`/plugin`、`/remote`、`/compact`、`/export`、`/update` — 交互式运行时控制。

## 02. 攻防世界图与抗压缩记忆 {#architecture}

每场测试状态均持久化至本地 `~/.pwnterm/state/pwnterm.db`（纯 Go WAL 模式 SQLite，权限 `0600`）与 `~/.pwnterm/blobs/sha256/` 内容寻址归档库：

- **结构化攻击图谱：** 主机、接口路由、服务指纹、多角色凭据、攻击假设、门禁反证、HTTP 证据对与已确认漏洞均落入强类型表，而非仅留在易丢失的对话上下文中。
- **扫描器输出自动蒸馏：** `subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei` 的海量原始输出自动按 SHA-256 归档冷存储，仅将结构化资产增量写入图谱并馈送模型。
- **状态回注式 `/compact`：** 上下文压缩裁剪历史对话前，引擎先刷盘关键事实，并自动回注当前任务快照（授权范围、代理锁状态、活跃接口、角色凭据、已确认漏洞与已排除死路），避免重复盲扫。

## 03. 范围门禁与命名代理路由 {#egress}

PwnTerm 在 Go 套接字与进程网关层强制执行边界控制，拒绝依赖易被子进程绕过的环境变量：

- **授权范围与目标门禁（Target Gate）：** 允许域名/CIDR、禁测路径（如 `!/admin/delete`）与速率限制在每次 HTTP 请求、重定向跳转、DNS 解析、受控浏览器导航及插件调用时逐跳核验。首次触碰未声明目标时自动弹出交互门禁（仅放行范围 / 放行并强制绑定代理 / 拒绝）。
- **命名代理配置（`/proxy`）：** 支持维护多套命名代理（如 `burp`、`corp-jump`、`wireguard-exit`），覆盖 `http`、`https`、`socks5`、`socks5h`、认证凭据与自定义 CA 证书，支持按任务绑定（`--proxy-llm` 可同时接管模型 API 流量）。
- **断连即锁死（Fail-Closed Kill-Switch）：** 一旦锁定的上游代理掉线或探活失败，立即掐断活动连接并锁死直连出口，严防回退宿主机真实 IP。

## 04. 真值体系、在线验证器与证据胶囊 {#verification}

PwnTerm 严格区分“模型猜测”与“服务端真值”：

1. **候选线索（`candidate`）：** 模型的初步怀疑或单次异常观测仅进入候选队列（`finding_candidates`），绝不直接虚增正式漏洞计数。
2. **已验证门禁反证（`control`）：** 目标正常拦截的 `401/403`、租户隔离与归属校验被记录为有效安全门禁（`security_controls`），与真漏洞清晰剥离。
3. **验证器确认漏洞（`verified`）：** 内置纯 Go 确定性在线验证器（`authz_diff`、`idor_object_probe`、`oob_canary`、`reflection_context`、`state_transition`）自动对目标重放基线请求、越权请求与负向对照请求。仅当出现可复现的权限/状态差异时才晋升为正式漏洞，并封存含 `manifest.json` SHA-256 清单、脱敏原始报文与一键复现脚本的 **证据胶囊（Proof Capsule）**，支持 `pwnterm verify --capsule` 离线审计或在线重放。

## 05. 战术 Playbook 与 OpenAPI 覆盖率矩阵 {#playbooks}

- **11 套内置漏洞挖掘 Playbook：** 按需渐进加载，覆盖 BOLA/BFLA 多角色权限矩阵、IDOR 与 GraphQL 对象图遍历、JWT/OIDC 会话缺陷、并发竞态（Race Condition）、SSRF 与云元数据探测、业务状态机跳步、批量赋值（Mass Assignment）、文件上传解析链、XSS/CSP DOM 验证、路径穿越及分页/导出越权泄露。
- **接口 × 角色覆盖率账本：** 自动导入 OpenAPI/Swagger、HAR 流量与爬取路由，维护 `接口 × 身份 × 测试类别` 覆盖矩阵，跨压缩轮次持续追踪漏测面。

## 06. 受控浏览器工作台 {#browser-fleet}

内置纯 Go Chrome DevTools Protocol（CDP）受控浏览器引擎，专为现代 SPA 前端、复杂 SSO/MFA 登录态与 DOM 级验证打造：

- **无头沙箱或接管已登录标签页：** 可启动预绑定任务代理与范围门禁的独立 Chrome 实例，也可通过 `--cdp-url` 附着到测试人员已登录的浏览器实例，将最新 Cookie / Bearer Token 一键同步至 `auth_matrix` 角色槽位。
- **DOM 与网络双栈取证：** 直接采集无障碍 DOM 树、存储状态、控制台日志、XHR/Fetch 报文对与页面截图并封入证据胶囊；开启 `/remote` 时支持远端画面流预览与人工接管。

## 07. 免密钥分布式多机集群（`/remote`、`hub`、`drone`） {#fleet}

在一个加密工作台内统筹本机、公网 VPS 与内网 SSH 跳板机，且无需向任何边缘机器下放昂贵的大模型 API Key：

- **主控推理 + 免密钥边缘节点：** 模型密钥仅保存在主控机；远端跳板机以 `pwnterm drone` 运行（支持 TLS 1.3 + SHA-256 证书指纹锁死反向连接，或零监听端口 SSH stdio 隧道），仅执行经范围与代理校验的受控工具调用。
- **按需开启 `/remote` 控制台：** 默认零监听端口；开启后在一个页面查看 `PWN-1..N` 任务看板、资产拓扑、HTTP 证据库、实时终端流、远端浏览器画面与 `[y/N/a]` 审批同步。

## 08. 签名插件平台与 OS 内核沙箱（`v3.5`） {#plugins}

支持通过 JSON-over-stdio 脚本、HTTP/SSE 服务、MCP Server、C2 桥接器或自定义二进制扩展工具面，并置于最小权限隔离之下：

- **Ed25519 数字签名与任务级白名单：** 支持生成密钥并打包单文件 `.pwnterm-plugin`（`pwnterm plugin keygen` / `pack`），结合本地信任库与 `plugins.lock.json` 校验摘要，按单场任务（`--task PWN-1`）显式授权启用而非全局裸奔。
- **OS 内核级沙箱强制隔离：** 插件清单声明的网络策略（`none` / `proxy-only` / `scoped`）、文件系统路径、环境变量白名单与超时上限，在 **macOS** 编译为原生 **Seatbelt**（`sandbox-exec` SBPL）规则，在 **Linux** 编译为 **`bubblewrap`**（`bwrap --unshare-net` 命名空间隔离）策略，确保第三方插件无法绕过代理熔断或偷读宿主机私钥。

## 09. 不可信目标防注入、宿主机加固与 Kestrel 基准评测 {#security}

- **终端转义剥离与污点隔离：** 工具输出在渲染前自动剥离危险 ANSI/OSC 控制序列，并对不可信目标响应附加污点边界，防止目标返回内容通过提示注入劫持测试流程。
- **宿主机凭据与运行态硬保护：** 文件、搜索、Bash 与持久终端统一拦截对 `~/.ssh`、云凭据及 `~/.pwnterm` 状态目录的读写访问。
- **Kestrel 权限审计基准靶场：** 内置可复现多租户评测靶场与原生 SQLite 真值评分器（`scripts/eval/kestrel_lab.py` & `native_score.py`），直接核验验证器确认的真阳性漏洞、安全门禁反证记录以及越界陷阱零发包。

请仅在获得明确授权的目标上使用。
