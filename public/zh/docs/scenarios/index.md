> Canonical HTML: https://pwnterm.sh/zh/docs/scenarios/ | Full index: https://pwnterm.sh/llms.txt

# 真实红队与安全评估场景实战

以下五个端到端剧本展示了如何将攻防世界图、渐进式安全原语、7 大在线验证器、免 MITM 受控浏览器、命名代理与免密钥跳板集群串联成确定性工作流。

## 场景一：多租户 SaaS API 越权审计（BOLA + BFLA + 被动 ID 流图）

1. **导入规范与多角色身份**：贴入 `openapi.json`（或源码目录由 `code_route_recon` 提取静态路由）与三组 Token（`org_admin`、`billing_viewer`、`tenant_b_admin`），`sync_recon` 自动初始化 `60 接口 × 4 身份 = 240` 个覆盖率单元格。
2. **被动对象流图定位候选**：常规探测流量入库后，调用 `id_flow_graph` 自动从 JSON 响应中提取租户/账单/密钥资源 ID 图谱，按跨角色暴露风险对 BOLA 候选排序，并用 `openapi_diff` 揪出未写入文档的影子路由。
3. **矩阵重放 + 双验证器实证**：
   - 读接口 `GET /api/v1/orgs/100/invoices/9001`：`traffic_replay_matrix` 发现跨租户 `200`，随即运行 `run_oracle(oracle="bola-diff", ...)` 完成基线、越权、未登录及 `nc-<16hex>` 负对照，晋升 `verified`。
   - 写接口 `PATCH /api/v1/orgs/100/plan`：运行 `run_oracle(oracle="bfla-write", ...)` 验证低权限写越权；已正常拦截的管理端接口由 `auth-boundary` 记为 `control_verified` 门禁反证。

## 场景二：SSO / 硬件 MFA 单页应用的免 MITM 评估

1. **启动持久化受控 Chrome**：执行 `/remote local`，让 Agent 调用 `browser(action="open", url="https://app.acme.test", profile="acme-okta-admin")`。无需安装自签 CA，Chrome CDP 自动将范围内全部 HTTPS 明文报文与 `ExtraInfo` 真实线头写入 `platform.db` FTS5 流量表。
2. **Web 独占人工接管过 MFA**：在网页端点击 **Take Control** 锁定 5 分钟租约（期间硬拦截 Agent 一切点击/关闭动作），手动完成 Passkey/扫码登录并在可疑按钮打下坐标批注，点击 **Release Control**。
3. **一键同步登录态与续期**：Agent 读取 `annotations`，调用 `identity_session(action="sync_from_browser", ...)` 按 RFC-6265 域名/路径隔离规则将 `HttpOnly` Cookie 同步至指定测试角色（后续过期可通过探活宏自动续期），再配合 `js_recon`、`ws_probe` 或 `http_race_probe` 深入测试业务流。

## 场景三：客户专线与本地 Burp Suite 多代理分流

1. **在 `0600` 的 `~/.pwnterm/config.json` 配置命名代理**：
   ```json title="~/.pwnterm/config.json（片段）"
   {
     "proxyProfiles": {
       "wg-exit": {"url": "socks5h://${WG_USER}:${WG_PASS}@10.8.0.1:1080", "remoteDns": true, "allowedTasks": ["PWN-3"]},
       "burp-local": {"url": "http://127.0.0.1:8080", "allowedTasks": ["PWN-3"]}
     }
   }
   ```
   `${WG_USER}` 等凭据仅在内存解析并从所有子进程环境变量中剥离，模型永远无法通过 `env` 窃取。
2. **绑定任务路由与独立熔断**：执行 `/proxy task set --default wg-exit --allow wg-exit,burp-local`。常规探测默认走 `wg-exit`；精细调试时单次传 `proxy_profile: "burp-local"`。若 Burp 关闭，仅该路由立即失败关闭（零直连回退），重启后 `/proxy profile reconnect burp-local` 即可恢复。

## 场景四：零模型密钥下放的跨公网 / 内网跳板穿透

```bash title="SSH 零端口纳管内网跳板 + TLS 指纹锁死公网侦察节点"
# 方式 A：通过现有 SSH 自动推送二进制并托管 `pwnterm drone --stdio`（远端 0 监听端口）
pwnterm node add dmz-pivot --ssh operator@203.0.113.45:22 --tags internal,dmz

# 方式 B：边缘节点通过 stdin 喂入令牌并锁死 Hub TLS 1.3 SHA-256 指纹反向连入
printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
  --connect wss://hub.example.test:8787 --tls-fingerprint sha256:4b9e...c01a --token-stdin --name recon-vps
```

工具附加 `node="deep-box", via="dmz-pivot"` 即可二跳穿透；主控预检与边缘 Drone 双重核验版本化 `RoESyncPayload`，所有放行与拦截均写入 `relay_audit` 台账。

## 场景五：对抗复核与 CI 免凭证回归重放 (`Proof Capsule`)

```bash title="交付前质疑复核 + 补丁上线后 CI 签名胶囊回归"
# 1. 零网络对抗式复核任务全部漏洞，剔除证据链不完整的伪结论，再导出零凭证胶囊
pwnterm review --task PWN-1 --exit-code
pwnterm proof export --finding fnd_8aaddd0ceaf7 -o capsules/bola-invoices.json

# 2. 研发修复后注入临时环境变量重放（自动校验胶囊与 request_mutator 签名摘要）
ADMIN_TOK="..." TENANT_B_TOK="..." pwnterm proof replay capsules/bola-invoices.json \
  --identities-file ./roles.json --task PWN-1
# 退出码 0 = PASS（漏洞仍在，阻断发布）；10 = FIXED（确认修复且基线/负对照正常）
```
