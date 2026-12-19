> Canonical HTML: https://pwnterm.sh/zh/docs/verification-and-proof/ | Full index: https://pwnterm.sh/llms.txt

# 服务端真值、确定性验证器与证据胶囊

通用大模型安全工具最饱受诟病的痛点是**“口头编造或夸大漏洞”**：目标前端路由对任意不存在的 URL 都返回 `200 OK` 的 SPA `index.html` 兜底外壳，或者某个公开接口返回了合法的 Swagger Schema 定义，大模型却在报告里写出“发现严重未授权敏感数据泄露”。

PwnTerm 在 `internal/platform` 与 `internal/verify` 层建立了严格的 **服务端真值（Server Truth）权威体系**——大模型的文字推理永远只是“待核验线索”，只有确定性证据才能给漏洞定性。

## 三态真值隔离：`candidate` vs `control` vs `verified`

| 权威状态 | 产生途径 | 计入正式漏洞数 `FindingCount`？ | 在报告与看板中的呈现位置 |
| --- | --- | --- | --- |
| **`candidate`（候选线索）** | 模型调用 `report_finding` 时的**唯一默认状态**（含 `verifier_agent` 辅助建议或自定义请求）。 | **否 (`0`)** | 单独列入报告末尾 **§11 未验证候选线索附录** 并注明局限性，绝不混入正式漏洞。 |
| **`control`（已验证安全门禁）** | 内置 `auth-boundary` 验证器实测确认受限角色被正常拦截（`401`/`403`/`404`）且管理员基线正常。 | **否 (`0`)** | 作为目标已生效的防御控制（`control_verified`）记录在案，**绝不**关联或晋升任何漏洞。 |
| **`verified`（已确认漏洞）** | 关联的 `TrustTarget` 真实证据持有 **`operator`**（操作员 CLI 签发）或白名单内置验证器（`oracle:bola-diff:v1`、`oracle:unauth-exposure:v1`）的有效收据。 | **是** | 列入报告核心 **§4 已确认漏洞正文**、CVSS 统计、看板计数，并允许导出证据胶囊。 |

### 证据来源信任分级 (`TrustAgent` vs `TrustTarget`)

- **`TrustAgent`**：模型自由撰写的文本、不带网关流量句柄的 `record_evidence` 备注以及 C2 命令回显产物。此类记录仅供人工研判参考，**无权**将候选晋升为正式漏洞。
- **`TrustTarget`**：由出口范围网关直接捕获的原始 HTTP 请求/响应对（`traffic`）、受控浏览器实时截图/下载文件及在线验证器探针记录。
- **读取时实时重算权威**：无论是单条漏洞还是多跳攻击链 `AttackPath.FullyVerified`，均在读取时根据同任务有效可信证据链（`supports` / `reproduces` 扣除 `contradicts`）动态重算；一旦支撑证据被推翻或删除，状态自动降级。

## 三大内置确定性在线验证器 (`run_oracle`)

PwnTerm 内置三款完全不依赖大模型的纯 Go HTTP 在线验证器（版本 `v1`）。每次调用 `run_oracle` 都**必须通过任务范围网关实时发包验证**（绝不基于历史缓存报文下结论；若未绑定受控出口网关则直接失败关闭），并生成带哈希摘要的结构化收据。

### 1. `bola-diff` — 对象级越权差异验证器（BOLA / IDOR）

用于实证水平平权或低权限 `attacker` 角色能够越权读取属于 `owner` 角色的数据对象：

1. **前置防呆校验**：核验目标 URL 与候选漏洞绑定一致性，强制比对 `owner` 与 `attacker` 凭据指纹（禁止同一账号自我对比），并拦截高权限账号扮作低权限攻击者的反向配置。
2. **四步实时探针序列**：
   - `baseline`（`owner` 所有者角色）→ 必须返回 `2xx` 且包含目标对象（可选断言 `owner_field == owner_value` 且不等于 `attacker_subject`）。
   - `positive`（`attacker` 越权角色）→ 必须返回 `2xx`，且剔除元数据类动态字段（`volatile_fields`，如 `request_id`、`timestamp`）后的规范化 JSON 与所有者对象一致。
   - `control`（`unauth` 未登录角色，自动剥离全部认证头与 Cookie）→ **必须被拒绝**（非 `2xx`），证明该接口并非公开接口。
   - `negative_control`（`attacker` 角色请求将末尾路径段替换为随机 `nc-<16hex>` 的不存在资源，如 `/api/v1/invoices/nc-7e3a91c04f2b8810`）→ **绝不能**返回相同对象或同款 `200` 兜底页。
3. **裁决结果**：全部断言通过签发 `vulnerable`（写入 `oracle:bola-diff:v1` 可信验证收据并晋升漏洞）；任一环节不满足返回 `insufficient`（保留候选状态，不污染账本）。

### 2. `unauth-exposure` — 未授权敏感信息暴露验证器

用于实证未登录态接口确实泄露了真实业务敏感字段，而非前端 SPA 软 200 路由兜底或公开 API Schema 文档：

1. **实时探针序列**：
   - `positive`（`unauth` 角色）→ 必须返回 `2xx`，命中全部声明的 `sensitive_markers` 且对应字段为非空标量值，同时**自动识别并剔除** OpenAPI / Swagger / JSON Schema 定义文档（含 `openapi`、`$schema`、`paths` 等特征）。
   - `baseline`（可选登录态 `baseline_role`）→ 核对响应一致性。
   - `negative_control`（`unauth` 角色访问同级随机不存在路径 `.../nc-<16hex>`）→ 必须返回非 `2xx` 或哈希/敏感键不匹配，一举击穿所有对任意路径都返回 `200 OK` 的单页应用假阳性。
2. **裁决结果**：`vulnerable`（签发 `oracle:unauth-exposure:v1`）或 `insufficient`。

### 3. `auth-boundary` — 管理边界有效拦截验证器

用于实证高权限管理接口确实对低权限角色实施了有效隔离（且非服务故障或 Token 过期所致）：

1. **实时探针序列**：
   - `baseline`（`admin` 角色）→ 访问目标管理接口返回 `2xx`，且 `admin` 的 `nc-<16hex>` 负对照返回非 `2xx`。
   - `positive`（`restricted` 受限角色列表，如 `["analyst", "unauth"]`）→ 全部被正常拒绝（`401`、`403` 或 `404`）。
   - `control`（`control_url`，如普通个人资料接口 `/api/v1/me`）→ 验证非 `unauth` 受限角色在普通接口仍能正常获得 `2xx`，证明其凭证鲜活有效、拦截确实针对该管理边界！
2. **裁决结果**：`boundary_enforced`（写入 `control_verified` 安全门禁证据，**绝不**晋升任何漏洞）或 `bypass_observed`（提示存在疑似权限绕过可供进一步取证）。

### 操作员手动权威确认 (`pwnterm evidence verify`)

针对盲 SSRF 带外回调、复杂并发竞态或浏览器交互型漏洞，操作员拥有专属命令行晋升权限：

```bash title="操作员手动签发证据确认"
pwnterm evidence verify \
  --task PWN-1 \
  --evidence ev_01j9abc... \
  --result confirmed \
  --note "已在测试环境回调监听器核实带外 DNS/HTTP 触发报文"
```

## 免凭证证据胶囊 (`Proof Capsule v1`)

任何经由 `bola-diff` 或 `unauth-exposure` 验证通过的正式漏洞，均可导出为一份可移植、确定性的 **`pwnterm.proof-capsule/1`** JSON 胶囊文件。

### 零秘密落盘与确定性哈希契约

- **仅存角色名，零密钥零报文体**：胶囊仅记录抽象角色符号名（如 `org_admin`、`tenant_b`、`unauth`）、脱敏校验后的 URL（敏感 Query 参数值自动替换为字面量 `"REDACTED"` 并登记键名至 `redactedQueryKeys`）、当时使用的固定 `nc-<16hex>` 负对照 URL、断言规则、基准状态码与响应体 SHA-256 哈希，以及导出时的任务范围与 RoE 版本哈希快照——**磁盘文件中绝不包含任何 `Authorization`、Cookie、Token 或原始响应正文**。
- **防篡改双摘要**：`capsuleId`（`pcap_<前24位十六进制>`）与 `capsuleDigest` 由规范化紧凑 JSON 经 SHA-256 确定性生成，改动任意字符均会在重放预检阶段被直接拒收。

### 导出与修复回归重放 (`export` & `replay`)

```bash title="导出胶囊并在补丁上线后回归验证"
# 1. 为已确认漏洞导出证据胶囊
pwnterm proof export --finding fnd_8aaddd0ceaf7 -o bola-invoices.capsule.json

# 2. 准备重放身份映射文件（支持引用 ${ENV} 环境变量，密钥无需落盘）
cat > replay-identities.json <<'EOF'
{
  "org_admin":      {"headers": {"Authorization": "Bearer ${STAGE_ADMIN_JWT}"}},
  "tenant_b_admin": {"headers": {"Authorization": "Bearer ${STAGE_TENANTB_JWT}"}},
  "query":          {"api_key": "${STAGE_QUERY_KEY}"}
}
EOF

# 3. 经由强制执行范围与 RoE 的出口网关重放（默认连续跑 2 轮且结果必须一致）
pwnterm proof replay bola-invoices.capsule.json \
  --identities-file replay-identities.json \
  --task PWN-1
```

### `pwnterm proof replay` 确定性退出码（可直接接入 CI 门禁）

| 退出码 | 状态标识 | 含义说明 |
| --- | --- | --- |
| **`0`** | `PASS` | 漏洞**依然存在**（多轮重放一致复现越权/泄露）。 |
| **`10`** | `FIXED` | **确认已修复**（越权断言已不再成立，且基线与负对照探针正常通过）。 |
| **`20`** | `INCONCLUSIVE` | 无法定论（两轮结果不一致、负对照异常或目标返回 5xx/网络超时）。 |
| **`30`** | `SCOPE` | 范围或策略拒绝（当前任务范围/RoE 哈希与胶囊快照不一致，或触发代理熔断，**未发出违规请求**）。 |
| **`40`** | `INVALID` | 胶囊哈希校验失败（文件被篡改）、缺少重放角色凭据或环境变量未解析。 |
| **`1`** | `ERROR` | 内部运行错误。 |

## 三套报告预设与离线证据包验签

- **`standard`（默认标准版）**：含测试范围、执行摘要、§4 已确认漏洞（脱敏请求响应 + 复现命令 + 修复建议）及 §11 未验证候选附录。
- **`executive`（高管摘要版）**：面向管理层与合规汇报，仅呈现范围、已确认漏洞标题/等级/CVSS、核心影响、修复路线图与候选统计——**彻底剔除所有原始 HTTP 报文、复现载荷与身份字段**。
- **`technical`（深度技术版）**：在标准版基础上完整附带证据资产清单、验证器收据账本、主机与 `接口×角色` 覆盖率矩阵以及攻击链真值评级附录。
- **离线验签（`pwnterm verify-bundle`）**：导出的证据 ZIP 包会自动遮蔽 `identities.json` 中的全部敏感值，交付客户后可在完全断网的机器上运行 `pwnterm verify-bundle evidence.zip` 重新校验每个文件的 SHA-256 与 `finding_verification.json` 真值权威性。
