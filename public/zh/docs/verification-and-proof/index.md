> Canonical HTML: https://pwnterm.sh/zh/docs/verification-and-proof/ | Full index: https://pwnterm.sh/llms.txt

# 服务端真值、7 大验证器与证据胶囊

为杜绝大模型把前端 SPA `200 OK` 兜底外壳、公开 Swagger 文档或单次报错吹成高危漏洞，PwnTerm 在服务端实施严格的 **真值隔离（Server Truth）**：模型的文字声明永远只是候选线索，只有确定性证据才能给漏洞定性。

## 三态权威与证据信任分级

| 状态 | 产生条件 | 计入 `FindingCount` | 报告呈现位置 |
| --- | --- | --- | --- |
| **`candidate`（候选线索）** | 模型调用 `report_finding` 的**唯一初始状态**。 | **否 (`0`)** | 归入报告末尾 **§11 未验证候选附录**。 |
| **`control`（已验证安全门禁）** | `auth-boundary` 实测低权限被拦截且管理员基线正常。 | **否 (`0`)** | 记为有效防御控制（`control_verified`），绝不关联漏洞。 |
| **`verified`（已确认漏洞）** | `TrustTarget` 真实证据持有 **`operator`** 或内置 `oracle:*:v1` 可信收据。 | **是** | 列入 **§4 已确认漏洞正文**，允许导出证据胶囊。 |

- **`TrustAgent` vs `TrustTarget`**：模型手写说明与 C2 文本回显记为 `TrustAgent`（无权晋升漏洞）；仅出口网关捕获的 HTTP 报文、OAST 回调、受控浏览器截图/下载文件拥有 `TrustTarget` 资格。单条漏洞与多跳 `AttackPath.FullyVerified` 均在读取时实时重算。

## 7 大内置确定性在线验证器 (`run_oracle`)

所有验证器均为不依赖 LLM 的纯 Go 状态机，**强制经任务范围网关实时发包**（无网关钩子直接失败关闭，绝不读旧缓存定论），并自动附带 `nc-<16hex>` 随机不存在路径等负对照剔除软 200 误报：

| 验证器 (`oracle`) | 适用漏洞类型 | 核心实时探针序列与判定不变量 |
| --- | --- | --- |
| **`bola-diff`** | 水平/跨租户对象读取越权 (BOLA/IDOR) | 校验 `owner`≠`attacker` 凭据指纹；实测 `owner` 2xx 基线、`attacker` 2xx 返回同构业务对象（剔除 `volatile_fields`）、`unauth` 被拒，且随机 `nc-<16hex>` 路径不返回同款 200 外壳。 |
| **`bfla-write`** | 写接口垂直功能越权 (BFLA) | 验证低权限角色对受保护状态变更/管理写接口（`POST`/`PUT`/`PATCH`/`DELETE`）越权写入成功，对比未登录拦截与负对照响应，签发可信收据。 |
| **`unauth-exposure`** | 未授权敏感数据/备份暴露 | 验证 `unauth` 返回 2xx、命中全部非空标量 `sensitive_markers`、自动识别并排除 OpenAPI/JSON Schema 定义文档，且同级 `nc-<16hex>` 负对照不匹配。 |
| **`auth-boundary`** | 管理边界有效隔离门禁 | 验证 `admin` 2xx（负对照非 2xx）、受限角色被 `401`/`403`/`404` 拒绝，且受限角色在普通 `control_url` 仍返回 2xx（排除 Token 失效），产出 `control_verified`。 |
| **`oast-callback`** | 盲 SSRF / 带外交互漏洞 | 关联 `oast_allocate` 生成的唯一令牌，实时触发探针并通过 `oast_poll` 核验带外 DNS/HTTP 回调命中与时间戳因果链。 |
| **`boolean-diff`** | 布尔盲注（SQLi / 表达式差分） | 交替多轮发送恒真（True）、恒假（False）与语法基线成对探针，验证状态码/结构化正文哈希呈确定性可重复分化（排除随机动态页抖动）。 |
| **`timing-diff`** | 时间盲注（延迟侧信道） | 交错多轮采集零延迟基线与受控延迟载荷的端到端耗时分布，满足严格统计延迟分离阈值且基线无网络抖动假阳性时才签发确认。 |

对于无法由上述 HTTP/OAST 状态机覆盖的复杂浏览器或内网漏洞，由操作员显式签发：
`pwnterm evidence verify --task PWN-1 --evidence ev_01j9... --result confirmed --note "人工复核确认"`。

## 离线对抗式质疑复核 (`pwnterm review`)

在交付报告或接入 CI 门禁前，运行 `pwnterm review`（零网络、零模型调用）用确定性怀疑规则对候选漏洞做“第二意见”挑刺：

- **直接驳回（Refute，退出码 `10`）**：`unobserved_privilege`（声称拿到域管/后台权限但无观测凭据）、`self_described_evidence`（仅凭目标自述文本当证据）、`asserted_verdict`（无支撑观测强行下定论）——被驳回项严禁作为有效结论交付。
- **追索证据（Needs Evidence，退出码 `20`）**：`missing_exchange`（缺真实报文对）、`missing_reproduction`、`speculative_impact`、`reflection_only`（纯回显未证明执行）、`error_not_impact`（单次 500 报错当漏洞）。
- **单向审慎原则**：`review` 只做驳回或要求补证，**绝不升级漏洞**；对已持有确定性验证器收据或已由工作区权威确认的真值保持弃权尊重。

```bash title="审查工作区任务或独立 JSON"
pwnterm review --task PWN-1 --exit-code   # 0=通过, 10=存在被驳回伪结论, 20=需补充实证
pwnterm review findings.json --json
```

## 免凭证证据胶囊 (`Proof Capsule v1`) 与报告验签

已确认漏洞可导出为 **`pwnterm.proof-capsule/1`** JSON：仅含角色符号名、脱敏 URL、固定 `nc-<16hex>` 负对照、断言规则、范围/RoE 哈希以及可选的已签名 **`request_mutator`（`mutator_id` 摘要绑定）**——**零 Token、零 Cookie、零响应正文落盘**。

```bash title="导出胶囊并在补丁上线后回归重放"
pwnterm proof export --finding fnd_8aaddd0ceaf7 -o bola.capsule.json
STAGE_ADMIN_JWT="..." STAGE_USERB_JWT="..." \
  pwnterm proof replay bola.capsule.json --identities-file replay-identities.json --task PWN-1
# 写方法胶囊重放需显式加 --confirm-writes（单轮执行）
```

| `proof replay` 退出码 | 标识 | 含义 |
| --- | --- | --- |
| **`0`** / **`10`** | `PASS` / `FIXED` | `0` = 漏洞**依然可复现**（默认连续 2 轮一致）；`10` = **确认已修复**（越权已拦截且基线与负对照正常）。 |
| **`20`** / **`30`** / **`40`** | `INCONCLUSIVE` / `SCOPE` / `INVALID` | `20` = 结果不一致或 5xx；`30` = 当前任务范围/RoE 不匹配（未发违规包）；`40` = 胶囊/变异器摘要被篡改或缺凭据。 |

交付时支持 `standard`（标准版）、`executive`（高管版：零原始报文与凭据字段）、`technical`（附证据台账、验证收据与覆盖率矩阵）三套报告模板；导出的脱敏证据 ZIP 可在断网环境用 `pwnterm verify-bundle evidence.zip` 离线核验全部文件 SHA-256 与真值账本。
