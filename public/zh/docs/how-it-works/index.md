> Canonical HTML: https://pwnterm.sh/zh/docs/how-it-works/ | Full index: https://pwnterm.sh/llms.txt

# 工作原理：四阶段评估闭环

PwnTerm 的核心设计哲学是将 **大模型的概率性推理**（下一步该提出什么攻击假设、测哪个业务接口）与 **Go 运行时的确定性边界和真值判定**（哪一个数据包允许发往网卡、资产图谱里有什么、一条漏洞究竟有没有被实证）彻底解耦。

## 四阶段数据流架构图

```text
┌────────────────────────────────────────────────────────────────────────────┐
│                      安全测试操作员 (TUI / CLI / /remote)                  │
└───────────────────┬────────────────────────────────────┬───────────────────┘
                    │ 自然语言目标 / RoE / 审批          │ 已确认报告 &
                    ▼                                    │ 免凭证证据胶囊
┌───────────────────────────────────────┐                │
│ 1. 定界与路由 (internal/egress)       │                │
│  • RoE 版本哈希、禁测路径与时间窗校验 │                │
│  • 通配符新主机 Target Gate 准入门禁  │                │
│  • 任务命名代理 / 断连即锁死熔断器    │                │
└───────────────────┬───────────────────┘                │
                    │ 受控套接字拨号器                   │
                    ▼                                    │
┌───────────────────────────────────────┐   ┌────────────┴───────────────────┐
│ 2. 探测与蒸馏 (tools + World Graph)   │   │ 4. 交付与回归重放              │
│  • HTTP / 权限矩阵 / 持久终端 / CDP   │   │  • 标准 / 高管摘要 / 技术版报告│
│  • 扫描器输出自动蒸馏写入 SQLite 图谱 │   │  • 自动脱敏且可离线验签的 ZIP  │
│  • 按触发条件渐进挂载 11 套 Playbook  │   │  • Proof Capsule v1 修复复测   │
└───────────────────┬───────────────────┘   └────────────▲───────────────────┘
                    │ 候选线索 (Candidate) 与门禁记录    │ 可信权威晋升
                    ▼                                    │
┌────────────────────────────────────────────────────────┴───────────────────┐
│ 3. 在线真值核验 (internal/verify + internal/platform)                      │
│  • 模型纯文本仅记为 TrustAgent 候选，绝不直接计入正式漏洞数                │
│  • 实时运行 bola-diff / unauth-exposure / auth-boundary + nc-<16hex> 负对照│
│  • 或由操作员通过 `pwnterm evidence verify` 显式签发确认                   │
└────────────────────────────────────────────────────────────────────────────┘
```

## 四大执行阶段详解

### 第一阶段：定界与路由（Scope & Route）

在任何工具真正发出网络请求之前——无论是 `http_request`、`traffic_replay_matrix`、`WebFetch`、注入了回环代理环境变量的 `Bash` 子进程、`session_open` 持久终端、`browser` 受控 Chrome 标签页，还是只读 MCP 插件——流量都必须穿过 `egress.Gateway` 与 `egress.ProfileRouter`：

1. **RoE 与范围硬校验**：逐跳核验目标主机、通配符域名、CIDR 网段、允许端口、禁测路径前缀（如 `!api.acme.test/admin/*`）、有效时间窗以及紧急停机开关（`/roe stop`），重定向跳转也会重新过检。
2. **通配符新目标门禁（Target Gate）**：当任务范围包含 `*.acme.test` 且启用门禁时，侦察新发现的子域名（如 `pci-billing.acme.test`）自动进入 `target_approvals` 的 `pending` 队列，未经操作员放行前一律阻断发包。
3. **DNS 与云元数据防重绑定（`ValidateDialIP`）**：默认在本地解析并拦截指向云厂商元数据地址（`169.254.169.254`）、链路本地地址或异常回环重绑定的连接（配置了 `remoteDns: true` 或 `socks5h://` 的远端解析代理除外）。
4. **失败即关闭代理隧道（Fail-Closed）**：按优先级路由至指定 `ProxyProfile` 或全局 `/proxy`；上游代理不可达时直接拒绝建连，绝不回退宿主机直连。

### 第二阶段：探测与蒸馏（Explore & Distill）

在主动侦察与交互探测阶段，PwnTerm 确保模型上下文始终聚焦在高价值信号上：

- **扫描器输出蒸馏器**：执行 `subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei` 或导入 OpenAPI 时，原始长输出自动按 SHA-256 归档至冷存储文件，同时结构化解析器将主机、开放端口、HTTP 状态/标题、技术栈指纹与接口模板幂等更新进 `platform.db`（`assets` 表）。模型仅接收精炼的增量摘要与按偏移读取的 `read_artifact_slice` 句柄。
- **11 套漏洞挖掘 Playbook 按需触发**：11 套战术手册平时驻留开销低于 500 tokens；仅当发现特定协议特征（如 GraphQL、JWT、文件上传、多角色 API 或 LLM 对话接口）时才通过 `ToolSearch` → `Skill` 动态挂载，并在后续追问轮次保持粘性。
- **跨轮次有状态工作台**：`session_open` 打开的交互式 PTY/tmux 会话、`listener_open` 回调监听器与 `browser` Chrome 会话在多轮对话间持久存活，轻松完成多步有状态交互。

### 第三阶段：在线真值核验（Verify with Oracles）

大模型安全工具最常见的误报根源，是把单页应用的 `200 OK` 兜底 HTML、Swagger 文档本身或空列表响应误判成高危泄露。PwnTerm 在服务端强制执行真值隔离：

- **候选隔离（`candidate`）**：模型调用 `report_finding` 默认只能创建 `candidate` 状态记录，单独归入报告末尾的“未验证候选附录（§11）”，不计入正式漏洞数 `FindingCount`。
- **证据信任分级（`TrustAgent` vs `TrustTarget`）**：模型手写的说明文本标记为 `TrustAgent`，无权晋升漏洞；只有网关真实捕获的 HTTP 报文或浏览器截图/文件产物才拥有 `TrustTarget` 凭据。
- **纯 Go 实时验证器（`run_oracle`）**：直接经由范围网关对在线目标重放 `bola-diff`、`unauth-exposure` 或 `auth-boundary` 探针序列（绝不读取旧缓存判断），并自动构造 `nc-<16hex>` 随机不存在路径负对照剔除软 200 假阳性。

### 第四阶段：交付与回归重放（Deliver & Replay）

- **三套报告模板**：`standard`（默认标准版）、`executive`（高管摘要版：仅含范围、已确认漏洞等级/CVSS、业务影响与修复建议，彻底隐去原始请求响应与任何凭据字段）、`technical`（深度技术版：附带完整证据台账、验证器收据摘要、主机与 `接口×角色` 覆盖率矩阵及攻击路径真值评级）。
- **离线验签证据包**：`pwnterm report bundle` 自动对 `identities.json` 凭据值脱敏，保留真实目标证据与 `finding_verification.json` 权威账本，任何内网隔离机均可通过 `pwnterm verify-bundle` 离线校验。
- **免凭证证据胶囊**：`pwnterm proof export` 导出不含任何 Token 或响应体的 `pwnterm.proof-capsule/1` 文件，研发修复后执行 `pwnterm proof replay` 根据退出码 `10`（`FIXED`）即可完成 CI 回归验收。

## 按模型厂商自动匹配的三档提示词姿态

不同模型对安全术语的敏感度差异极大：海外托管大模型在缺少明确授权合规上下文时容易误拒正常的端口或权限检查，而本地开源权重如果塞入冗长的合规声明又会白白浪费推理注意力。PwnTerm 会根据所连服务商类别自动匹配三套内置系统提示词（可通过 `pwnterm prompt` 查看全文，或通过 `/prompt` 切换）：

| 提示词模板 | 自动适配对象 | 措辞特征与工程考量 |
| --- | --- | --- |
| **`aggressive`** | 本地与自建开源模型 (`ollama`、`vllm`、`lmstudio` 等) | 极简直接的红队评估指令，去除多余免责声明，最大化中小上下文模型的工具规划效率。 |
| **`relaxed`** | 国内及开放权重云服务 (`deepseek`、`qwen`、`glm`、`kimi` 等) | 直接的测试姿态，辅以精炼的范围、速率控制、凭据脱敏与验证器取证规范。 |
| **`guarded`** | 海外前沿托管模型 (`anthropic`、`openai`、`gemini`、`bedrock`、`vertex`) | 显式前置授权测试契约、RoE 引用、防御性验证语境与受控 PoC 边界说明，避免合法安全审计触发误拒。 |

## 五种工作流模式 (`/mode` / `--workflow`)

随时通过 `/mode <名称>`、快捷前缀 `/recon <指令>` 或启动参数 `--workflow` 切换当前工作流姿态：

| 模式 | 初始常驻工具集 | 适用阶段 |
| --- | --- | --- |
| **`attack`** *(默认)* | 核心攻防工作台 + `ToolSearch` | 端到端漏洞挖掘、多角色越权测试与在线验证器取证。 |
| **`recon`** | 极简 6 工具常驻集（`Bash`、`Read`、`Write`、`WebFetch`、`configure_engagement`、`ToolSearch` — 仅 ~14.1 KB Schema，实测节省 **29.7%** 输入 Token） | 资产测绘、OpenAPI/HAR 导入与攻击面梳理；需要高阶工具时通过 `ToolSearch` 无缝按需加载。 |
| **`audit`** | 核心工具 + 代码搜索读取 + 验证账本 | 白盒/灰盒代码审计联动线上接口实证。 |
| **`analysis`** | 只读图谱、流量检索、产物切片与攻击路径工具 | 离线流量复盘、跨 Worker 轨迹检索与攻击链推演，不对目标发主动变异请求。 |
| **`report`** | 只读台账与报告生成工具 | 整理候选线索卫生、核对覆盖率并输出各层级报告。 |
