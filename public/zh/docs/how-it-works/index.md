> Canonical HTML: https://pwnterm.sh/zh/docs/how-it-works/ | Full index: https://pwnterm.sh/llms.txt

# 工作原理：四阶段评估闭环

PwnTerm 将 **大模型的概率性推理**（提出假设、设计探针）与 **Go 运行时的确定性边界和真值判定**（网卡出站门禁、SQLite 状态图谱、在线验证器收据）彻底解耦。

## 四阶段执行闭环

1. **定界与路由（`internal/egress`）**：`http_request`、`raw_http_request`、`http_race_probe`、`ws_probe`、`oast_poll`、`Bash`/PTY 回环代理与受控 Chrome 全部经由套接字网关出站，逐跳校验版本化 RoE、通配符 Target Gate、防云元数据重绑定（`ValidateDialIP`）、范围漂移告警以及失败即关闭（Fail-Closed）的命名代理隧道。
2. **探测与蒸馏（Tools + World Graph）**：扫描器（`subfinder`、`httpx`、`naabu`、`nmap`、`ffuf`、`nuclei`）及 OpenAPI/GraphQL/gRPC 规范输出按 SHA-256 归档冷存储并蒸馏入 `platform.db`；受控 Chrome 通过 CDP 零 MITM 自动将范围内 HTTPS 明文报文写入 FTS5 全文流量库。
3. **在线真值核验（`internal/verify`）**：模型 `report_finding` 默认仅记为 `candidate`（不计入正式漏洞数 `FindingCount`）。唯有通过 7 大纯 Go 实时验证器（`run_oracle`）或操作员 `pwnterm evidence verify` 签发收据才晋升 `verified`；交付前还可用 `pwnterm review` 执行零网络对抗式质疑复核。
4. **交付与回归重放**：一键导出 `standard` / `executive` / `technical` 三档报告、自动遮蔽凭证且支持 `pwnterm verify-bundle` 离线验签的 ZIP 证据包，以及支持 `request_mutator` 签名重放的免凭证 `Proof Capsule`。

## 三层渐进式工具与能力按需生长

为避免海量工具 Schema 挤占上下文并破坏 KV-Cache 前缀，PwnTerm 采用三层按需挂载架构：

| 层级 | 默认驻留成本 | 覆盖能力与安全门禁 |
| --- | --- | --- |
| **1. 80 个内置安全原语** | 默认仅常驻 **15 个**核心工具（`recon` 模式仅 **7 个**） | 其余 65 个专用工具通过常驻 `ToolSearch` 按需挂载：协议与竞态（`raw_http_request`、`http_race_probe` 单包/末字节屏障竞态、`request_mutator` 沙箱 JS/Python 签名变异、`ws_probe` CSWSH 矩阵、`oast_allocate`/`oast_poll`）、身份与越权流图（`identity_session`、`traffic_replay_matrix`、`id_flow_graph`、`run_oracle`）、测绘与白盒审计（`js_recon`、`openapi_diff`、`code_route_recon` 多框架源码路由提取、`vuln_intel` 离线 SemVer 匹配）及 PTY / Chrome 工作台。 |
| **2. 40 个红队 CLI 适配器** | 启动探活并缓存 `Catalog (* = on PATH)` 摘要 | 自动扫描 `PATH` 与 `~/go/bin`、`~/.local/bin`、`~/.cargo/bin`、Homebrew 标记就绪二进制，省去盲测 `command -v` 轮次。`tool_catalog` 只读查配方；缺工具时仅主交互会话可通过 `tool_install` 提议安装 `SKILL.md` 及白名单 `brew`/`apt`/`go`/`pipx`/`cargo` 包，强制弹出真人 `[y/N]` 审批卡（`--yes` / `bypass` / 非交互 / 子 Agent / `--readonly` / 代理熔断锁死一律拒绝）。 |
| **3. 5 个内置第一方插件** | 常驻只读 `plugin_search` | 覆盖 `c2-caldera`、`c2-sliver`、`mcp-cve-kb`、`playbook-authz-review`、`report-executive-brief`。主 Agent 可通过 `plugin_install` 提议安装，同样强制真人 `[y/N]` 一次性票据审批，且模型永不接触密钥。 |

## 三档自动匹配的提示词姿态 (`pwnterm prompt` / `/prompt`)

| 模板 | 自动匹配服务商 | 工程定位 |
| --- | --- | --- |
| **`aggressive`** | 本地与自建模型 (`ollama`、`vllm`、`lmstudio`) | 极简直接的红队指令，省去冗余声明，最大化中小窗口规划效率。 |
| **`relaxed`** | 国内与开放权重云 (`deepseek`、`qwen`、`glm`、`kimi`) | 直接测试姿态，配齐精炼的范围、限速、脱敏与验证器取证规范。 |
| **`guarded`** | 海外托管前沿模型 (`anthropic`、`openai`、`gemini`、`bedrock`、`vertex`) | 显式前置授权契约、RoE 引用与受控 PoC 边界，避免合法审计触发误拒。 |

## 五档工作流模式 (`/mode` / `--workflow`) 与物理只读开关

| 模式 / 开关 | 工具面裁剪策略 | 适用场景 |
| --- | --- | --- |
| **`attack`** *(默认)* | 15 常驻核心 + `ToolSearch` 可挂载全量工作台 | 端到端漏洞挖掘、多身份越权、竞态探测与在线验证器取证。 |
| **`recon`** | 7 常驻极简核心（`Bash`、`Read`、`Write`、`WebFetch`、`configure_engagement`、`plugin_search`、`ToolSearch`） | 低 Token 消耗资产测绘、OpenAPI/GraphQL/gRPC 导入与攻击面梳理。 |
| **`audit`** | 核心工具 + 代码检索 + `code_route_recon` / `js_recon` / `openapi_diff` / `vuln_intel` / `id_flow_graph` | 白盒/灰盒源码审计联动接口面梳理。 |
| **`analysis`** | 仅挂载只读图谱、流量检索、静态分析与攻击路径工具 | 离线流量复盘、跨 Worker 轨迹检索与攻击链推演，零主动发包。 |
| **`report`** | 只读台账与文档编辑工具 | 整理候选卫生、核对覆盖率并生成各层级报告。 |
| **`--readonly` / `--disallow-tools`** | **物理级工具剥离与权限预检硬拦截**（`--yes` 亦不可绕过） | 严格禁止一切 Shell、写文件、委派、C2、配置修改与主动网络请求，或按名称禁用指定工具。 |
