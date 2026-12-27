> Canonical HTML: https://pwnterm.sh/zh/docs/remote-and-fleet/ | Full index: https://pwnterm.sh/llms.txt

# Web 工作台 (`/remote`) 与免密钥分布式集群

PwnTerm **默认零监听端口、纯本地运行**。需要可视化看板、受控浏览器人工接管或跨公网 VPS 与内网多层跳板机协同作战时，可按需启用 `/remote`、`pwnterm daemon`、`pwnterm hub` 与无状态 `pwnterm drone`。

## 三种部署拓扑

| 拓扑模式 | 启动方式 | 传输与密钥边界 |
| --- | --- | --- |
| **本机按需工作台** | TUI 内输入 `/remote local` | 仅监听 `127.0.0.1`，60 秒一次性引导令牌兑换 `HttpOnly; SameSite=Strict` Cookie + 会话绑定 HMAC `X-PwnTerm-CSRF`。 |
| **SSH 零开放端口集群** | `pwnterm node add <name> --ssh user@host:22` | 主控独享模型 API Key 与 `platform.db`；通过现有 SSH 管道托管 `pwnterm drone --stdio`，**远端机器 0 新增监听端口**。 |
| **自托管加密控制中心** | `pwnterm hub --tls-auto` + `pwnterm drone --connect wss://...` | 非回环地址强制 TLS 1.3（支持自带证书、mTLS `--tls-client-ca`、`--allow-cidr`）；内网节点用 `pwn_rt_` 令牌 + SHA-256 证书指纹锁死反向连入。 |

## Web 工作台六大视图

1. **任务看板（`PWN-1..N`）**：待办、进行中、待批阻塞、复核中、已完成五列流转，支持底栏实时 Steer 发指令。
2. **攻击面与资产地图**：按主机、端口、指纹、接口模板与未测覆盖率缺口即时过滤。
3. **漏洞与证据库（Proof Vault）**：分栏检视 `verified` 真值漏洞与 `candidate` 候选、FTS5 脱敏报文对，一键导出报告与 `.zip` 证据包。
4. **分屏实时 CLI（Split-Pin）**：同屏并排监看本机与多台跳板机的工具流，远程裁决 `[y/N/a]` 与 L3 分支审批。
5. **受控浏览器工作台**：实时画面、5 分钟独占人工接管、坐标批注与 300 帧录屏回放。
6. **中英切换与受控热更新**：右上角即时切语言；支持 SHA-256 校验热更新（`--disable-web-update` 或 `PWNTERM_WEB_UPDATE=0` 可禁用）。

## 免密钥 `pwnterm drone` 接入与二跳穿透审计 (`node` + `via`)

边缘 Drone **不存任何大模型 API Key，也不落盘 `platform.db`**，彻底消除跳板机失陷导致密钥与客户数据泄露的风险：

```bash title="SSH 零端口纳管 vs 反向 WSS 指纹锁定接入"
# 方式一：SSH 自动推送同架构二进制并常驻守护 stdio 通道（断线自动重连，--no-upload 可跳过上传）
pwnterm node add kali-dmz --ssh operator@10.0.4.12:22 --key ~/.ssh/id_ed25519 --tags dmz,internal

# 方式二：在 Hub 签发可吊销的节点令牌，从不出公网的内网机器通过 stdin 喂入令牌反向连入
pwnterm hub --tls-auto --admin-user admin --admin-pass "$HUB_PASS" --mint-runtime-token internal-box
printf '%s\n' "$PWN_RT_TOKEN" | pwnterm drone \
  --connect wss://hub.example.test:8787 --tls-fingerprint sha256:8f31c4...9d2e \
  --token-stdin --name internal-box --tags corp-lan
```

- **单跳与二跳穿透**：`http_request`、`Bash`、`session_open`、`browser`、`Agent` 与 `browser_agent` 均支持传入 `node="kali-dmz"` 或二跳 `node="deep-worker", via="kali-dmz"`（可用 `pwnterm node relay` 设默认跳板）。
- **主控 + 边缘双端核验（`relay_audit`）**：主控发令前先按生效 RoE 预检，越界立即拒绝并写入 `relay_audit`；目标 Drone 在本地拨号或拉起进程前再次对照已同步的版本化 `RoESyncPayload` 校验时间窗、停机开关与范围。
- **无头值守与告警通知**：`pwnterm daemon` 支持绑定唯一授权 Chat ID 的 Telegram 控制器（`--telegram-token` + `--telegram-chat`），或用 `pwnterm notify add` 配置带签名校验的 Webhook / 飞书群推送。
