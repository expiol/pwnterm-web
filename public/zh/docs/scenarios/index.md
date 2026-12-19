> Canonical HTML: https://pwnterm.sh/zh/docs/scenarios/ | Full index: https://pwnterm.sh/llms.txt

# 真实红队与安全评估场景实战

本章通过五个典型的企业级授权评估场景，展示如何把 PwnTerm 的攻防世界图、命名代理路由、确定性在线验证器、受控浏览器、免密钥跳板集群与证据胶囊串联成闭环工作流。

## 场景一：多租户 SaaS API 权限矩阵审计（BOLA 与 BFLA）

**目标：** 对拥有 60 个接口的 `api.acme.test` 在三个业务角色（`org_admin`、`billing_viewer`、`tenant_b_admin`）下做彻底的水平与垂直越权审计，做到既不漏测边角路由，也不被前端软 200 响应误导。

### 实战步骤

1. **导入 OpenAPI 与三组角色凭证**：
   启动 `pwnterm`，在对话中贴入 `openapi.json` 地址与三组测试 Token。PwnTerm 自动建好 `PWN-1`、把三组身份写入 `identities` 表，并通过 `sync_recon(openapi_json=...)` 将 60 条路径模板导入 `assets`。
2. **基于覆盖率账本系统性推进**：
   先用 `/mode recon` 低成本梳理接口鉴权元数据，再切回 `/mode attack`。Agent 调用 `list_untested_assets` 读取 `60 接口 × 4 身份（含 unauth）= 240` 个待测单元格，逐一推进而非随机乱撞。
3. **矩阵重放 + 在线验证器实证**：
   - 在 `GET /api/v1/orgs/100/invoices/9001` 上，`traffic_replay_matrix` 显示 `org_admin -> 200`、`tenant_b_admin -> 200`、`unauth -> 401`。
   - Agent 先登记 `candidate` 候选，随即调用 `run_oracle(oracle="bola-diff", owner="org_admin", attacker="tenant_b_admin", owner_field="org_id", owner_value="100")`。
   - 验证器实时重放三方请求，并自动请求随机不存在资源 `/api/v1/orgs/100/invoices/nc-a81f04c92d11e07b` 确认返回 `404` 而非通用 `200` 壳页面，签发 `oracle:bola-diff:v1` 收据将漏洞晋升为 **`verified`**。
   - 在管理接口 `POST /api/v1/admin/users` 上，`run_oracle(oracle="auth-boundary", ...)` 验证低权限角色均被 `403` 正常拦截且其 Token 在 `/api/v1/profile` 依然存活，记为 **`control_verified`（有效安全门禁）**，不产生任何误报噪声。
4. **一键交付**：执行 `/report markdown technical`，输出包含完整验证收据与 `60 × 4` 接口覆盖率附录的深度技术报告。

---

## 场景二：带企业级 SSO / 硬件 MFA 的现代单页应用（SPA）测试

**目标：** 评估受 Okta Passkey / 硬件密钥 MFA 保护的前端应用 `https://app.acme.test`——纯无头脚本无法独立完成首次强认证登录。

### 实战步骤

1. **开启 `/remote` 并启动命名持久化浏览器配置**：
   在 TUI 执行 `/remote local` 打开本地 Web 工作台，让 Agent 使用持久化 Profile 打开目标登录页：
   ```json
   {"action": "open", "url": "https://app.acme.test", "profile": "acme-okta-admin"}
   ```
   受控 Chrome 全程锁定在任务范围网关下（含 `--proxy-bypass-list=<-loopback>`），任何跨域埋点或跳出范围的 `302` 重定向均被网关自动拦截。
2. **Web 界面一键人工接管（Take Control）完成 MFA**：
   切到网页端 **受控浏览器（Browser）** 视图，点击 **人工接管（Take Control）** 获取 5 分钟独占租约（接管期间 Agent 的一切页面点击/关闭动作会被确定性挂起拒绝，绝不会在你输验证码一半时乱跳页面）。在实时画面中完成 SSO + MFA 登录，在页面可疑组件上点击打一个坐标批注（*“重点测修改席位数触发的 GraphQL 变更请求”*），点击 **释放接管（Release Control）**。
3. **提取 `HttpOnly` 会话并委派 `browser_agent`**：
   Agent 读取你的坐标批注（`browser(action="annotations")`），通过 CDP `browser(action="cookies")` 导出包含 `HttpOnly` 在内的完整登录态同步进 `upsert_identity`，并委派 `browser_agent` 深入验证前端路由与接口；同时本地 300 帧录屏回放器可随时拖动复盘每一步页面变化。

---

## 场景三：多代理分流（客户白名单专线 + 本地 Burp Suite 抓包）

**目标：** 常规探测流量必须走客户加白过的 WireGuard SOCKS5 出口（`socks5h://10.8.0.1:1080`），而构造精细 PoC 时希望按需切到本地 Burp Suite（`http://127.0.0.1:8080`）留存审计，且任一隧道掉线绝不能漏出本机直连 IP。

### 实战步骤

1. **在 `~/.pwnterm/config.json` 定义命名代理配置**：
   ```json title="~/.pwnterm/config.json（片段）"
   {
     "proxyProfiles": {
       "wg-exit": {
         "url": "socks5h://${WG_SOCKS_USER}:${WG_SOCKS_PASS}@10.8.0.1:1080",
         "remoteDns": true,
         "allowedTasks": ["PWN-3"],
         "description": "客户白名单 WireGuard 远端解析出口"
       },
       "burp-local": {
         "url": "http://127.0.0.1:8080",
         "allowedTasks": ["PWN-3"],
         "description": "本地 Burp Suite 抓包监听"
       }
     }
   }
   ```
   `${WG_SOCKS_USER}` 等环境变量仅在内存解析，启动 `Bash`/PTY 子进程前会被自动从环境变量表中剥离，模型无法通过 `env` 偷看代理密码。
2. **绑定任务默认路由与允许白名单**：
   ```text
   /proxy task set --default wg-exit --allow wg-exit,burp-local
   ```
3. **按需切换与独立断连熔断**：
   常规调用默认走 `wg-exit`；需要进 Burp 时工具只需传 `proxy_profile: "burp-local"`。若 `burp-local` 未启动或中途关闭，仅该Profile 路由立即失败关闭（绝不回退直连或串流到其他代理），修好后执行 `/proxy profile reconnect burp-local` 即可恢复。

---

## 场景四：零模型密钥下放的跨公网 / 内网跳板机协同

**目标：** 用本地笔记本做主控（独享大模型 API Key 与 `platform.db`），同时指挥一台公网侦察 VPS（`recon-vps`）与一台仅能 SSH 登录的 DMZ 内网跳板机（`dmz-pivot`）测试内网 `10.24.0.0/16` 资产。

### 实战步骤

1. **零端口 SSH 纳管与 TLS 指纹反向接入**：
   ```bash title="主控端与边缘节点接入"
   # 方式 A：SSH 零开放端口纳管（自动推送同架构二进制并托管 `pwnterm drone --stdio`）
   pwnterm node add dmz-pivot --ssh operator@203.0.113.45:22 --tags internal,dmz

   # 方式 B：公网 VPS 反向连接自托管 Hub（标准输入传 Token 防 ps 泄露 + SHA-256 证书指纹锁死）
   printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
     --connect wss://hub.example.test:8787 \
     --tls-fingerprint sha256:4b9e...c01a \
     --token-stdin --name recon-vps --tags external
   ```
2. **单跳与二跳穿透（`node` + `via`）双端审计**：
   外网测绘指定 `node="recon-vps"`；内网探测指定 `node="dmz-pivot"`（或 `node="deep-box", via="dmz-pivot"`）。主控预检与边缘 Drone 会双重校验版本化 `RoESyncPayload`，所有跨节点放行与拦截尝试均不可篡改地记入 **Relay Audit** 审计台账，并可在 `/remote` 分屏终端实时并行监看。

---

## 场景五：研发移交与修复后 CI 免凭证回归重放 (`Proof Capsule`)

**目标：** 在不向研发团队泄露任何测试账号 Token 或敏感响应报文的前提下，交付可一键验证修复效果的回归用例。

### 实战步骤

1. **导出零凭证证据胶囊**：
   ```bash
   pwnterm proof export --finding fnd_8aaddd0ceaf7 -o capsules/fnd-bola-invoices.json
   ```
   胶囊内仅保留角色符号名（`org_admin`、`tenant_b_admin`、`unauth`）、脱敏 URL、锁定的 `nc-<16hex>` 负对照路径、断言条件与 SHA-256 摘要，**零 Token、零 Cookie、零响应体**。
2. **研发修复后在 CI 中注入临时环境变量一键重放**：
   ```bash
   ADMIN_TOK="..." TENANT_B_TOK="..." \
     pwnterm proof replay capsules/fnd-bola-invoices.json \
       --identities-file ./roles.json --task PWN-1
   ```
   - 返回码 `0`（`PASS`）：越权**依然存在**（两次一致性重放均复现），流水线直接阻断上线！
   - 返回码 `10`（`FIXED`）：越权请求已被拦截，且所有者基线与负对照均正常，确认修复有效！
