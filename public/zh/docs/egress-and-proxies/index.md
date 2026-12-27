> Canonical HTML: https://pwnterm.sh/zh/docs/egress-and-proxies/ | Full index: https://pwnterm.sh/llms.txt

# 授权规则 RoE、目标门禁与命名代理路由

向越界资产发包，或在 VPN/SOCKS5 抖动时回退宿主机直连暴露真实 IP，是红队测试最致命的合规事故。PwnTerm 不依赖易被绕过的子进程环境变量，而是在 Go 套接字层（`internal/egress`）接管全部工具、持久终端与受控 Chrome 流量。

## 四道串联出口防线与范围漂移检测

每次底层拨号前（涵盖 `http_request`、`raw_http_request`、`http_race_probe`、`request_mutator`、`ws_probe`、`oast_poll`、`WebFetch`、`Bash`/PTY 回环代理、受控 Chrome 及只读 MCP），请求必须依次通过四道关卡：

1. **RoE 与范围硬校验**：核验紧急停机开关、时间窗、允许域名/CIDR、端口及禁测路径前缀（含 `30x` 重定向与 `request_mutator` 变异后目标 URL 的二次钉死复检）。
2. **通配符 Target Gate 门禁**：当范围含 `*.acme.test` 且开启门禁时，新发现子域名在 `target_approvals` 未达 `approved` 前一律阻断。
3. **DNS 与云元数据守卫（`ValidateDialIP`）**：默认在本地解析并拦截指向 `169.254.169.254` 云元数据、链路本地或异常回环重绑定的连接（显式启用 `remoteDns: true` 或 `socks5h://` 除外）。
4. **代理路由与断连熔断（Fail-Closed）**：按优先级送入命名代理或全局 `/proxy`；上游不可达时直接拒绝建连，**零直连回退**。

> [!NOTE]
> **范围漂移检测（Scope-Drift Detection）**：网关在滑动窗口内跨独立主机与子网统计所有越界/风控拦截事件（默认阈值：8 次拦截、涉及 5 个主机且跨越 2 个子网，15 分钟冷却）。触发时向操作员发出漂移告警提示复审 RoE，**绝不自动放宽范围**。

## 交战规则 (`RoE`) 与通配符目标门禁 (`Target Gate`)

RoE（`--roe <file.yaml|json>` 或 `/roe`）是带递增版本号与 SHA-256 哈希的不可变授权合约；Agent 仅能通过 `propose_roe` 提议草案，须经操作员批准才签发生效，并随 `RoESyncPayload` 全量同步至远端 `drone`。

```bash title="TUI /roe 与命令行 Target Gate 常用操作"
# TUI 内查看版本哈希、诊断 URL 规则匹配或一键紧急停机
/roe show
/roe explain https://api.acme.test:8443/v1/admin/purge
/roe stop        # 立即冻结一切目标发包（/roe resume 恢复）

# 裁决通配符（如 *.acme.test）下自动挂起的新发现子域名（TUI 内可用 /targets）
pwnterm target list --task PWN-1
pwnterm target approve sso-staging.acme.test --task PWN-1
pwnterm target deny pci-legacy.acme.test --task PWN-1   # 永久拉黑：后续重复扫出亦不放行
```

## 全局代理熔断 (`Kill-Switch`) 与命名代理配置 (`Proxy Profiles`)

- **全局锁定代理（`--proxy` / `/proxy custom`）**：一旦上游代理断连，立即切断活动套接字、锁死直连出口（连同 `tool_install` 与带网沙箱插件一并拒绝）、暂停后台任务并清空 `scratchpad/`，直至执行 `/proxy reconnect` 或 `/proxy clear`；加 `--proxy-llm` 可强制模型 API 一并走代理。
- **任务级命名代理（`Proxy Profiles`）**：仅由操作员定义于 `0600` 的 `~/.pwnterm/config.json`，模型只见代理 `id`、不见 URL 与密码：

```json title="~/.pwnterm/config.json（片段）"
{
  "proxyProfiles": {
    "corp-exit": {
      "url": "socks5h://${CORP_PROXY_USER}:${CORP_PROXY_PASS}@10.99.0.2:1080",
      "remoteDns": true,
      "allowedTasks": ["PWN-1", "PWN-4"]
    },
    "burp": {"url": "http://127.0.0.1:8080"}
  }
}
```

| 命名代理安全不变量 | 运行时保障 |
| --- | --- |
| **四级路由优先级** | `单次调用 proxy_profile` **>** `子 Agent 运行态继承` **>** `任务 defaultProxyProfile` **>** `全局 /proxy`（`ws_probe` 与 `oast_poll` 同样仅接受回环代理或已授权 `proxy_profile`）。 |
| **`${ENV}` 内存解析与剥离** | 环境变量凭据仅在内存解析，并在派生 `Bash`、PTY、MCP 子进程前从环境表中彻底抹除。 |
| **绑定任务的回环令牌** | 为 `Bash`/PTY 签发 `<taskID>:<token>@127.0.0.1:<port>` 随机令牌，服务端凭令牌强制执行对应子任务的狭窄 RoE。 |
| **共享边界 + 独立熔断** | 换代理绝不绕过 RoE、Target Gate 或 WAF 限速；单个命名代理掉线仅熔断该路由，不误伤其他并行代理（全局 `/proxy` 锁死时则封禁全部路由）。 |
| **交互扩权与复用复检** | 修改 `allowedProxyProfiles` 必须交互终端真人确认（`--yes` 无效）；复用已有 Chrome 或 `session_send` 时每次重验白名单。 |

```text title="TUI 命名代理管理"
/proxy profiles
/proxy task set --default corp-exit --allow corp-exit,burp
/proxy profile reconnect burp
```
