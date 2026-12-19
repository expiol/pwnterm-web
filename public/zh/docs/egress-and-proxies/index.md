> Canonical HTML: https://pwnterm.sh/zh/docs/egress-and-proxies/ | Full index: https://pwnterm.sh/llms.txt

# 授权规则 RoE、目标门禁与命名代理路由

在真实的红队演练与授权渗透测试中，哪怕向越界资产发出一个探测包，或者在 VPN / SOCKS5 隧道抖动掉线时回退宿主机直连漏出操作员真实 IP，都可能引发严重的合规与安全事故。普通 CLI Agent 仅靠往子进程塞 `HTTP_PROXY` 环境变量，极易被自定义工具忽略或断连回退。PwnTerm 在 Go 套接字网关层（`internal/egress`）构筑了四道不可绕过的出口防线。

## 四层串联出口校验管线

每一次工具发包——无论来自 `http_request`、`traffic_replay_matrix`、`run_oracle`、`WebFetch`、`Bash` 回环代理、`session_open` 持久终端、`browser` 受控 Chrome 还是只读 MCP 插件——在建立底层连接前都必须依次通过四道关卡：

```text
工具发起网络请求 (HTTP / 矩阵重放 / 验证器 / Bash / PTY / Chrome / MCP)
   │
   ▼
[1. RoE 与范围策略校验]     ──► 检查紧急停机开关、生效时间窗、允许域名/CIDR、
   │                            允许端口及禁测 URL 路径前缀（含 30x 逐跳复检）
   ▼
[2. 通配符 Target Gate 门禁]──► 若主机由通配符 (*.acme.test) 匹配且开启门禁：
   │                            要求 target_approvals 表中状态必须为 "approved"
   ▼
[3. DNS 与目标 IP 安全守卫] ──► 本地解析并通过 ValidateDialIP 拦截 169.254.169.254
   │                            云元数据、链路本地与异常回环重绑定 (remoteDns/socks5h 除外)
   ▼
[4. 代理路由器与熔断开关]   ──► 路由至解析出的 v3.2 命名代理或全局 /proxy；
                                一旦上游代理不可达 -> 立即失败关闭（零直连回退！）
```

## 交战规则 (`RoE`) 版本合约

任务的交战规则（通过 `--roe <file.yaml|json>` 加载或在 TUI 内用 `/roe` 管理）是一份**不可变、带递增版本号与 SHA-256 哈希摘要**的授权策略，完整记录于 `roe_versions` 表中：

- **默认安全、操作员显式授权**：破坏性变更、压力/拒绝服务类测试默认一律拒绝；如客户书面授权确需测试特定高危项，可由操作员在 RoE 中显式声明并在审批卡片二次确认（不设僵化的永久写死禁令，也不允许模型私自越权）。
- **模型仅可提议，操作员批准才生效**：Agent 可根据对话调用 `propose_roe` 起草规则草案，但必须经操作员确认签发新版本与新 SHA-256 哈希后才真正生效。
- **一键诊断与紧急拉闸**：
  ```text title="TUI /roe 常用指令"
  /roe show                              # 查看当前生效的 RoE 版本及 SHA-256 哈希
  /roe history                           # 查阅不可篡改的 RoE 历史版本链
  /roe explain https://api.acme.test:8443/v1/admin/purge
  /roe stop                              # 立即拉下紧急停机开关，冻结一切目标发包
  /roe resume                            # 解除紧急停机开关
  ```
- **跨边缘节点全量同步**：当任务调度到远端 `pwnterm drone`（含远端受控浏览器）执行时，`RoESyncPayload` 会把完整版本化 RoE 同步至边缘节点，在边缘侧拨号前本地强制核验时间窗、过期时间与停机开关。

## 通配符新目标门禁 (`Target Gate`)

客户授权范围经常写成 `*.acme.test`，但子域名枚举往往会扫出第三方托管 CNAME、蜜罐陷阱或脆弱的旧核心账务主机（如 `pci-legacy.acme.test`）。

开启任务 `target_gate_enabled` 后：

1. **精确白名单自动放行**：`include` 中明确写死的主机（如 `api.acme.test`）直接处于 `approved` 状态。
2. **通配符新发现主机自动挂起（`pending`）**：枚举落入 `*.acme.test` 的未知新主机自动进入 `target_approvals` 待审队列，出口网关与后台假设调度器均暂停向其发包。
3. **仅限操作员裁决且拒绝永久置顶**：
   ```bash title="操作员管理 Target Gate"
   pwnterm target list --task PWN-1
   pwnterm target approve sso-staging.acme.test --task PWN-1
   pwnterm target deny pci-legacy.acme.test --task PWN-1   # 永久拒绝：后续重复扫出也绝不自动放行
   ```
   TUI 内可直接使用 `/targets` 查看或审批。注意：`target approve` 仅放行已落在任务通配符范围内的子域名，绝不会突破原有 RoE 边界。

## 全局代理锁定与断连熔断 (`Kill-Switch`)

针对单隧道评估场景（`--proxy socks5://127.0.0.1:1080` 或 `/proxy custom`）：

- 所有测试工具流量强制经由本地出口网关打入锁定的上游代理；加上 `--proxy-llm`（或 `/proxy llm toggle`）可连同大模型 API 请求一并强制走代理。
- **掉线熔断清理（`handleProxyDisconnect`）**：一旦全局锁定代理断开或探活失败，PwnTerm 立即切断所有活动套接字、锁死直连出口、暂停后台自主任务并清空临时 `scratchpad/` 目录，直到你恢复隧道并执行 `/proxy reconnect`（或显式 `/proxy clear`）。

## 命名代理配置 (`Proxy Profiles`，`v3.2+`)

复杂项目往往需要**在同一会话中按任务或按工具分流多条代理隧道**——例如常规探测走客户加白的 WireGuard SOCKS5 专线，而复核单点请求时切到本地 Burp Suite 抓包，或者两个并行子任务分别走不同出口节点。

### 在 `~/.pwnterm/config.json` 定义命名代理

代理配置仅能由操作员写入 `0600` 权限的 `~/.pwnterm/config.json`；大模型永远看不到代理 URL 与账号密码，只能通过安全的 `id` 选择路由：

```json title="~/.pwnterm/config.json"
{
  "version": 2,
  "proxyProfiles": {
    "corp-exit": {
      "url": "socks5h://${CORP_PROXY_USER}:${CORP_PROXY_PASS}@10.99.0.2:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1", "PWN-4"],
      "description": "客户白名单出口（远端 DNS 解析）"
    },
    "burp": {
      "url": "http://127.0.0.1:8080",
      "description": "本地 Burp Suite 抓包代理"
    }
  }
}
```

### `egress.ProfileRouter` 七项安全不变量

| 安全机制 | 运行时保障细节 |
| --- | --- |
| **四级路由优先级** | `单次工具调用 proxy_profile 显式指定` **>** `Agent / browser_agent 子任务运行态继承` **>** `任务默认 defaultProxyProfile` **>** `全局 /proxy`。 |
| **`${ENV}` 凭据纯内存解析与环境剥离** | `${CORP_PROXY_USER}` 等变量仅在加载配置时于内存中解析，并从所有 `Bash`、`session_open` 与 MCP 子进程环境变量中**彻底抹除**，杜绝通过 `env` 命令套取代理密码。 |
| **绑定任务的回环鉴权令牌** | 针对 `Bash`（如 `curl`）与 `session_open`（含 `tmux` 单窗格 `env` 包装），网关签发服务端随机令牌 `<taskID>:<token>@127.0.0.1:<port>`，凭令牌反查并强制执行对应子任务的狭窄 RoE 与流量归属（绝不信任客户端自报用户名）。 |
| **共享范围门禁与 WAF 限速** | 切换 `proxy_profile` 与基础网关共享同一套 `ScopePolicy`、RoE、Target Gate 与 WAF 退避计数器，**换代理绝不可能绕过禁测路径或频率限制**。 |
| **独立熔断不误伤全局** | 某个命名代理（如 `burp`）未开或断开时，指定该代理的调用立即失败关闭（零直连回退、零串流回退），但不会触发全局 `scratchpad` 清空或打断走其他代理的并行任务；反之若**全局** `/proxy` 处于熔断锁死态，所有命名代理同样一并拒绝出网。 |
| **仅限交互终端变更任务代理策略** | 修改任务的 `defaultProxyProfile` 或扩大 `allowedProxyProfiles` 必须由操作员在交互终端确认，`--yes`、`AutoApprove` 与 `bypassPermissions` 均无权静默扩权。 |
| **持久终端与浏览器复用复检** | `browser(action="open")` 复用已有浏览器会话或 `session_send` 向持久终端发指令时，每次都会重新核验该会话绑定的 `ProxyProfile` 是否仍在当前任务白名单内（撤权即时生效）。 |

```text title="TUI 内管理命名代理"
/proxy profiles                                        # 查看所有命名代理及熔断状态（自动隐去密码）
/proxy task show                                       # 查看当前任务绑定的默认代理与允许列表
/proxy task set --default corp-exit --allow corp-exit,burp
/proxy profile reconnect burp                          # 重新探活并解锁该代理及其关联的浏览器网关
/proxy task clear                                      # 清除当前任务的代理绑定
```
