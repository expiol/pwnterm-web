> Canonical HTML: https://pwnterm.sh/zh/docs/remote-and-fleet/ | Full index: https://pwnterm.sh/llms.txt

# Web 工作台 (`/remote`) 与免密钥分布式集群

PwnTerm **默认零监听端口、纯本地运行**。当你需要多任务看板、受控浏览器人工接管、离开电脑时远程监看审批，或者需要同时调度公网侦察 VPS 与内网多层 SSH 跳板机协同完成复杂红队任务时，只需按需启用 `/remote`、`pwnterm daemon`、`pwnterm hub` 与无状态 `pwnterm drone` 边缘节点。

## 三种典型部署拓扑

```text
拓扑 A — 本机按需可视化 (/remote local)
  [本地 TUI 主控] ◄── 127.0.0.1:8787 (60 秒一次性引导 Cookie + HMAC CSRF) ──► [本地浏览器工作台]

拓扑 B — SSH 零开放端口多机集群 (pwnterm node add)
  [操作员笔记本：独享大模型 API Key + platform.db]
       │
       ├── SSH 标准输入输出管道 (远端 0 监听端口!) ──► [公网 VPS: pwnterm drone --stdio]
       └── SSH 标准输入输出管道 (远端 0 监听端口!) ──► [DMZ 跳板机: pwnterm drone --stdio]
                                                              └──► 内网目标 10.24.0.0/16

拓扑 C — 自托管加密控制中心 (pwnterm hub + TLS 1.3 指纹锁定)
  [远端浏览器] ── HTTPS TLS 1.3 ──► [pwnterm hub (0.0.0.0:8787, TLS 1.3)]
                                       ▲                    ▲
       反向 WSS + SHA-256 证书指纹锁死 │                    │ 反向 WSS + pwn_rt_ 令牌
                       [笔记本主控节点]┘                    └[不出公网的内网边缘 Drone]
```

## Web 工作台传输加密与防跨站攻击加固

无论是在 TUI 内输入 `/remote` 启动本地界面，还是独立运行 `pwnterm daemon` / `pwnterm hub`，Web 控制台均内置严格的鉴权与来源校验：

- **本地 60 秒一次性引导与 CSRF 防护（`/remote local`）**：执行 `/remote` 时自动在 `127.0.0.1` 签发有效期仅 60 秒的一次性引导令牌并自动拉起浏览器兑换为 `HttpOnly; SameSite=Strict` 会话 Cookie，所有状态变更请求强制校验 `Origin` 与会话绑定的 HMAC-SHA256 `X-PwnTerm-CSRF` 请求头（任何跨源恶意网页探测均被直接拒绝：`cross-origin state-changing request rejected`）。
- **非回环地址强制 TLS 1.3**：监听非 `127.0.0.1` 地址时默认严禁明文 HTTP；传入 `--tls-auto` 会自动生成持久化的 ECDSA P-256 TLS 1.3 证书并打印 SHA-256 指纹，也支持自带证书（`--tls-cert`/`--tls-key`）、双向认证 mTLS（`--tls-client-ca`）与源 IP 白名单（`--allow-cidr`）。
- **一页统管六大视图**：
  1. **任务看板（`PWN-1..N`）**：对齐 Multica/Linear 体验的状态列（待办、进行中、待审批阻塞、复核中、已完成）、活跃节点徽章与底部实时发指令栏。
  2. **攻击面与资产地图**：按主机、端口、技术栈指纹、OpenAPI 路由与未测覆盖率单元格快速检索。
  3. **漏洞与原始证据库（Proof Vault）**：清晰分栏展示已验证真值漏洞与候选线索、脱敏原始 HTTP 请求响应对，支持一键导出 `.zip` 证据包与三档报告。
  4. **分屏实时 CLI（Split-Pin）**：同一页面分屏并排查看本机与多台跳板机的实时工具执行流，远程处理 `[y/N/a]` 工具确认与 L3 分支审批。
  5. **受控浏览器工作台**：实时画面预览、5 分钟人工接管租约、坐标打点批注与本地 300 帧录屏回放。
  6. **语言下拉切换与一键在线热更新**：右上角即时切换简体中文 / English；支持点击更新后自动完成 SHA-256 校验升级并平滑重启服务（可通过 `--disable-web-update` 或 `PWNTERM_WEB_UPDATE=0` 禁用）。

## 免密钥边缘执行节点 (`pwnterm drone`)

把昂贵的大模型 API Key 或完整的客户测试数据库拷到公网临时 VPS 或多人共用的内网跳板机上极不安全。`pwnterm drone` 让同一个 `pwnterm` 二进制以**无状态、零凭据边缘模式**运行：

- **零大模型密钥、零本地数据库**：Drone 节点不保存任何模型配置，也不落盘 `platform.db`；一切推理决策全部留在你的主控端。
- **接入方式一：SSH 零开放端口自动托管（`pwnterm node add`）**
  ```bash title="通过现有 SSH 一键纳管跳板机"
  pwnterm node add kali-dmz \
    --ssh operator@10.0.4.12:22 \
    --key ~/.ssh/id_ed25519 \
    --tags dmz,internal
  ```
  主控机通过 SSH 连接远端，若远端尚无匹配版本的 `pwnterm` 会自动上传同架构二进制（加 `--no-upload` 可跳过），并在后台常驻守护 `pwnterm drone --stdio`。**远端机器全程无需开放任何新监听端口**，网络闪断后主控守护协程会自动重连。
- **接入方式二：TLS 1.3 证书指纹锁定反向连接（`--connect wss://...`）**
  当内网机器无法从外部 SSH 连入、但允许向外发起加密连接时：
  ```bash title="在 Hub 签发专用节点令牌并从内网反向接入"
  # 1. 在自托管 Hub 上签发可随时吊销的 pwn_rt_ 节点令牌
  pwnterm hub --tls-auto --admin-user admin --admin-pass "$HUB_PASS" --mint-runtime-token internal-box

  # 2. 在内网机器上通过标准输入喂入令牌（绝不暴露在 ps 进程命令行中）并锁死 TLS 证书 SHA-256 指纹
  printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
    --connect wss://hub.example.test:8787 \
    --tls-fingerprint sha256:8f31c4...9d2e \
    --token-stdin \
    --name internal-box \
    --tags corp-lan
  ```

## 二跳跨网穿透 (`node` + `via`) 与双端 `relay_audit` 审计

`http_request`、`Bash`、`session_open`、`browser`、`Agent` 与 `browser_agent` 均支持附加 `node` 与 `via` 参数：

- **单跳执行（`node="kali-dmz"`）**：直接在 `kali-dmz` 节点执行，受该节点同步的任务 RoE 网关约束。
- **二跳中继穿透（`node="deep-worker", via="kali-dmz"` 或 `pwnterm node relay` 预设默认跳板）**：流量经由 `kali-dmz` 穿透至隔离内网节点。
- **主控 + 边缘双端范围核验与 `relay_audit`**：
  1. **主控预检（Preflight）**：请求进入集群流之前先按当前生效 RoE 预检；一旦越界立即拦截并在 `relay_audit` 表写下 `denied` 审计行（记录规范化源节点 ID、`via` 中继节点 ID、目标主机、RoE 哈希与拒绝原因）。
  2. **边缘二次硬校验**：目标 Drone 收到指令后，在本地拨号或拉起进程前再次对照已同步的版本化 `RoESyncPayload` 核验时间窗、停机开关与范围，杜绝任何状态不同步导致的越界发包。

## 无头守护模式与 Telegram / 飞书通知联动

在长周期值守服务器上运行 `pwnterm daemon`，还可按需配置仅限单一授权 Chat ID 操控的 Telegram Bot 长轮询控制器（`--telegram-token` + `--telegram-chat`），或通过 `pwnterm notify add` 注册带签名校验的 Webhook / 飞书群通知，在高危真值漏洞确认或 L3 分支等待审批时第一时间收到推送。
