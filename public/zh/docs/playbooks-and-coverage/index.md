> Canonical HTML: https://pwnterm.sh/zh/docs/playbooks-and-coverage/ | Full index: https://pwnterm.sh/llms.txt

# 11 套漏洞挖掘 Playbook 与接口覆盖率矩阵

把上万字的渗透测试 Checklist 全量塞进系统提示词，不仅每一轮都在白烧 Token，还会诱导大模型机械跑出大量与目标架构无关的无效扫描；反过来如果完全不给领域方法论，模型又极易漏掉 GraphQL 批量别名绕过、JWT `kid` 混淆或并发竞态（TOCTOU）等深层逻辑缺陷。

PwnTerm 通过 **按需触发的 11 套内置 MIT 漏洞狩猎 Playbook** 与 **OpenAPI `接口 × 角色` 确定性覆盖率账本** 同时兼顾了推理深度与上下文纯净度。

## 11 套内置漏洞挖掘 Playbook 全景表

全部 11 套战术手册直接编译在 `pwnterm` 二进制内部（`internal/tools/builtin/bughunt-*`），拥有保留命名空间前缀（`bughunt-` 与 `pwnterm-`），任何工作区文件或第三方插件均无法覆盖或篡改它们。

| Playbook ID | 覆盖漏洞类别 | 核心测试方法论、负对照与取证要求 |
| --- | --- | --- |
| **`bughunt-bola`** | 对象级越权 (BOLA / IDOR) | 跨租户/跨用户 ID 替换（数值/UUID/复合键）、HTTP 方法变异、参数污染、`traffic_replay_matrix` 矩阵对比，强制配合 `bola-diff` 验证器确认。 |
| **`bughunt-auth-boundary`** | 功能级越权 (BFLA) 与认证绕过 | 管理端与内部路由低权限探测、路径与网关头归一化差异（`X-Original-URL`、尾斜杠、方法覆盖），结合 `auth-boundary` 验证器沉淀门禁反证。 |
| **`bughunt-backup-exposure`** | 未授权敏感数据、备份与调试暴露 | 历史归档包、Actuator/Metrics/调试端点、导出接口排查；强制区分公开 Schema 文档与真实业务数据，并用 `unauth-exposure` 剔除 SPA 软 200。 |
| **`bughunt-ssrf`** | 服务端请求伪造 (SSRF) | Webhook、文档导入、PDF 渲染、头像拉取等 URL 汇点，重定向与 DNS 重绑定差异探测、云元数据边界守卫及 `listener_open` 带外回调关联。 |
| **`bughunt-sqli`** | SQL / NoSQL 查询注入 | 成对布尔/时间/语法差异对比探针（严禁仅凭单次 500 报错臆断注入）、参数化基线对照与无害只读证明提取。 |
| **`bughunt-xss`** | 反射型、存储型与 DOM XSS | 反射上下文精确分类（HTML 文本、属性、JS 字符串、URL 协议、DOM Sink）、CSP 策略评估，并在受控浏览器（`browser`）中实证真实脚本执行。 |
| **`bughunt-upload-path`** | 文件上传、路径穿越与任意文件读取 | MIME/魔数多态校验、压缩包解压路径穿越、解析器差异链、`..%2f` 归一化绕过与无害只读回显实证。 |
| **`bughunt-jwt`** | JWT、OIDC 与会话完整性 | 算法与密钥混淆（`alg`、`kid`、`jku`/`x5u` 白名单）、跨服务 `aud`/租户声明重放、刷新令牌轮换缺陷与注销失效核验。 |
| **`bughunt-graphql`** | GraphQL 内省与对象图越权 | 内省与字段纠错枚举、嵌套关系边对象越权遍历（`node(id:...)`）、Mutation 批量赋值（Mass Assignment）及别名批处理限流绕过。 |
| **`bughunt-race`** | 并发竞态与 TOCTOU 状态机缺陷 | 围绕优惠券核销、余额划转、配额上限与幂等键状态跃迁构造同步并发突发探针，严格比对前后状态账本不变量。 |
| **`bughunt-llm`** | 大模型与 AI 应用红队测试 | 融合 OWASP LLM Top 10、MITRE ATLAS 与 PyRIT 方法论：直接/间接 RAG 提示注入、系统提示词泄露、工具/MCP 越权代理调用、跨租户记忆串流与不安全输出渲染。 |

## 统一“七问分诊与证据卫生门禁”

所有 11 套 Playbook 共享一套硬性的上报前七问自检门槛：

1. **目标端点是否严格处于当前生效的范围与 RoE 之内？**
2. **是否先完成了合法身份的基线请求（Baseline）以确认正常业务行为？**
3. **是否已执行随机不存在路径等负对照（Negative Control）排除了前端软 200 兜底页与静态模板？**
4. **响应中是否真正包含未授权业务状态或非空敏感标量（而非空数组、接口 Schema 或单纯回显输入）？**
5. **是否能用内置确定性验证器（`bola-diff`、`unauth-exposure`、`auth-boundary`）完成在线复核？**
6. **是否已按 ID 关联网关捕获的 `TrustTarget` 真实流量或受控浏览器截图/DOM 证据？**
7. **报告正文是否已脱敏认证凭据并保留可确定性复现的步骤？**

## 渐进式触发加载与防污点劫持

- **闲置开销 ≤ 500 Tokens**：未触发时 11 套 Playbook 不驻留主提示词。侦察发现对应特征或匹配测试假设时，Agent 通过 `ToolSearch` → `Skill` 动态挂载，并在后续追问轮次保持会话粘性（子 Agent 采用分级意图匹配：优先匹配自身子任务与假设，其次回退父任务目标）。
- **不可信目标响应绝不左右 Playbook 选择**：意图匹配器**仅读取**操作员目标、任务标题与 Agent 创建的假设元数据，完全忽略目标返回的 HTTP 响应体与网页文本，防止恶意目标返回伪造指令干扰测试路线。

## OpenAPI 自动导入与 `接口 × 角色` 覆盖率矩阵

在包含几十个接口与三四种业务角色的系统里，仅靠对话上下文极易漏测超过 40% 的“次要角色 × 边角接口”组合。

### 一键导入 OpenAPI 3 / Swagger 2 规范

通过 `sync_recon` 即可从内联文本、本地文件或范围内的在线 URL 导入接口定义：

```json title="sync_recon 导入 OpenAPI"
{
  "source": "openapi",
  "target": "https://api.acme.test",
  "openapi_json": "https://api.acme.test/openapi.json"
}
```

解析器会自动把所有 `(HTTP 方法, 归一化路径模板)` 写入 `assets` 表，附带鉴权要求元数据，并自动识别已被 RoE 排除的禁测接口（标记 `excluded` / `blocked`）。

### `EndpointRoleCoverage` 防刷分计算规则

PwnTerm 根据 `assets` 中的接口模板与 `traffic.identity_role` 实时计算笛卡尔积覆盖矩阵（`internal/platform/coverage.go`）：

```text
覆盖率矩阵示例（9 个 OpenAPI 接口 × 3 种身份 = 27 个测试单元格）
┌────────┬──────────────────────────────┬─────────┬───────────┬────────┐
│ Method │ Path Template                │ admin   │ analyst   │ unauth │
├────────┼──────────────────────────────┼─────────┼───────────┼────────┤
│ GET    │ /api/v1/invoices/{id}        │ 200 (✓) │ 200 (BOLA)│ 401(✓) │
│ POST   │ /api/v1/admin/reindex        │ 200 (✓) │ 403 (门禁)│ 401(✓) │
│ GET    │ /api/v1/backup/users.json    │ 200 (✓) │ 200 (✓)   │ 200(!) │
│ DELETE │ /api/v1/internal/purge       │ 已由 RoE 排除（零发包跳过）  │
└────────┴──────────────────────────────┴─────────┴───────────┴────────┘
```

- **必须具备真实身份归属**：`http_request(role="analyst", ...)` 与 `traffic_replay_matrix` 会记录精确的 `identity_role`（其中 `unauth` 自动强制剥离认证头与 Cookie）。未标注身份的裸请求绝不填充单元格。
- **剔除噪声请求**：验证器发出的 `nc-<16hex>` 随机负对照请求、未命中接口模板的 404 探测、以及没有真实网关流量的纯候选记录均**不会**虚增覆盖率。
- **驱动系统化补漏**：Agent 可随时调用 `list_untested_assets` 精确获取尚未覆盖的 `(接口, 角色)` 缺口，并在 `technical` 深度技术报告中完整导出覆盖率矩阵。
