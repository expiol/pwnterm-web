> Canonical HTML: https://pwnterm.sh/zh/docs/playbooks-and-coverage/ | Full index: https://pwnterm.sh/llms.txt

# 15 套漏洞挖掘 Playbook、默认 OPSEC 实战规范与覆盖率矩阵

全量常驻上万字安全 Checklist 会浪费 Token 并稀释核心禁令，完全不给红线又会导致开局扫全端口、注册 `pentest1` 或顺手拖库。PwnTerm 通过 **双层默认 OPSEC 实战规范（`pwnterm-tradecraft`）**、**按需触发的 15 套内置 MIT Playbook** 与 **`接口 × 角色` 覆盖率账本** 兼顾底线纪律、推理深度与上下文纯净度。

## 双层默认实战规范与 OPSEC 护栏（`pwnterm-tradecraft`）

1. **L1 任务态常驻硬红线（`# Engagement`）**：仅在绑定安全任务后自动注入主会话、子 Agent 与并发假设 Worker（日常非安全对话 0 开销）：
   - **WAF 先验感知与渐进式测绘**：先发低噪 `GET/HEAD` 识别 WAF/CDN/限流头；端口严格按「被动提取 → 核心业务端口 → Top 100/1000」递进，**严禁开局暴力扫 `1-65535`**；遇 `429`/`403`/TCP `RST` 立即降速熔断。
   - **高仿真测试人格与生产防事故**：自注册账号强制使用贴合目标语种的自然普通人名（**严禁 `pentest*`、`hacker`、`test123`**），凭据即刻纳管至 `upsert_identity` / `identity_session`，写操作仅限自建对象；严禁未授权爆破锁号，严禁并发打爆短信/邮件/支付/大模型计费等高副作用接口。
   - **最小证明（默认严禁拖库）与清理台账**：默认止步 `version()`/`current_user`/`COUNT(*)` 或 `LIMIT 1..3` 脱敏样本（除非用户明确要求或读取单一 CTF `flag`）；创建的测试账号与上传文件通过 `memory_note(action="record_cleanup")` 记入 `/cleanup` 与脱敏导出包 `cleanup_manifest.json`。
2. **L2 内置默认技能 `pwnterm-tradecraft`（`SKILL.md` + 3 份渐进式 `references/`）**：常驻 `# Skill catalog`，命中 WAF/账号命名/最小证明/全端口/清理意图时自动加载，亦可按需调用 `Skill` 查阅 `recon-and-waf.md`、`identity-and-safety.md` 与 `minimal-proof-and-cleanup.md`。

## 15 套内置漏洞挖掘 Playbook（闲置开销 ≤ 500 Tokens）

全部手册编译在二进制内（保留 `bughunt-` / `pwnterm-` 前缀，不可被工作区或插件覆盖），仅在命中操作员目标或假设特征时通过 `ToolSearch` → `Skill` 动态挂载，**绝不读取目标返回报文选型**以防恶意响应劫持路线：

| Playbook ID | 覆盖漏洞类别 | 核心原语与真值取证要求 |
| --- | --- | --- |
| **`bughunt-ad-adcs`** | 域内证书服务审计 (`ESC1..ESC8`) | `ad_triage` 离线解析 Certipy/BloodHound 导出，核验模板注册权限、EKU/SAN 与证书冒用边界。 |
| **`bughunt-ad-kerberos`** | Kerberos 委派与票据攻击面 | `ad_triage` 排查非约束/约束/基于资源的约束委派（RBCD）、Kerberoast、AS-REP Roast 与高危 ACL 边。 |
| **`bughunt-cloud-iam`** | 云 IAM、K8s RBAC 与 Terraform | `cloud_audit` 离线审计 `iam:PassRole`、`sts:AssumeRole`、特权容器与 `terraform.tfstate` 泄露。 |
| **`bughunt-privesc-linux`** | Linux 本地提权与容器边界 | `sudo -l`、SUID/Capabilities、systemd/cron 写路径、容器命名空间与 `bin_triage` ELF 保护位核查。 |
| **`bughunt-bola`** | 对象级水平越权 (BOLA / IDOR) | `id_flow_graph` 跨角色 ID 候选排序、`traffic_replay_matrix` 对比，配合 `bola-diff` 验证器确认。 |
| **`bughunt-auth-boundary`** | 功能级垂直越权 (BFLA) 与认证绕过 | 管理路由与网关头归一化探测；写越权走 `bfla-write` 实证，有效拦截走 `auth-boundary` 记门禁反证。 |
| **`bughunt-backup-exposure`** | 未授权敏感数据、备份与调试暴露 | `js_recon` 与 `openapi_diff` 发现影子路由，用 `unauth-exposure` 排除公开 Schema 与 SPA 软 200。 |
| **`bughunt-ssrf`** | 服务端请求伪造 (SSRF) | URL 汇点与重定向/DNS 差异探测，联动 `oast_allocate` / `oast_poll` 与 `oast-callback` 验证器实证。 |
| **`bughunt-sqli`** | SQL / NoSQL 查询注入 | 严禁凭单次 500 臆断（会被 `pwnterm review` 拦截），强制使用 `boolean-diff` 或 `timing-diff` 成对验证。 |
| **`bughunt-xss`** | 反射型、存储型与 DOM XSS | 精确区分 HTML/属性/JS/DOM 上下文与 CSP，在受控 `browser` 中实证真实执行而非仅看文本回显。 |
| **`bughunt-upload-path`** | 文件上传、路径穿越与任意文件读取 | MIME/魔数多态、解压路径穿越、`raw_http_request` / `..%2f` 归一化绕过与无害只读回显。 |
| **`bughunt-jwt`** | JWT、OIDC 与会话完整性 | `alg`/`kid`/`jku` 混淆、跨服务 `aud` 重放，配合 `request_mutator` 动态重签与注销失效核验。 |
| **`bughunt-graphql`** | GraphQL 内省与对象图越权 | `sync_recon` 导入 GraphQL、嵌套 `node(id:...)` 越权遍历、Mutation 批量赋值与别名限流绕过。 |
| **`bughunt-race`** | 并发竞态与 TOCTOU 状态机缺陷 | 使用 `http_race_probe` 发送单连接 HTTP/2 多流单包（`h2_single_packet`）或 HTTP/1.1 末字节屏障突发请求。 |
| **`bughunt-llm`** | AI / LLM 应用红队测试 | 融合 OWASP LLM Top 10 与 ATLAS：直接/间接 RAG 注入、系统提示泄露、工具/MCP 越权调用与跨租户串流。 |

### 上报前统一“七问分诊门禁”

每套 Playbook 均强制自检：(1) 目标是否在生效 RoE 内；(2) 是否完成合法基线请求；(3) 是否通过 `nc-<16hex>` 等负对照排除软 200；(4) 是否含真实未授权状态/敏感标量（非空壳/Schema/纯回显）；(5) 能否由 7 大在线验证器复核；(6) 是否关联 `TrustTarget` 网关报文或浏览器截图；(7) 是否已脱敏凭据并可通过 `pwnterm review` 审查。

## 多源路由导入与 `接口 × 角色` 覆盖率矩阵

除传统扫描外，PwnTerm 支持四类接口资产自动汇聚并计算 `(HTTP 方法, 归一化路径模板) × (已登记角色 + unauth)` 覆盖矩阵：

1. **规范导入（`sync_recon`）**：一键导入 OpenAPI 3、Swagger 2、GraphQL Schema 或 gRPC 反射路由，自动标记被 RoE 排除的禁测端点（`excluded`）。
2. **白盒源码与前端提取（`code_route_recon` / `js_recon`）**：静态扫描 Express、Next.js、FastAPI、Flask、Spring、Gin、Laravel 路由与缺失鉴权中间件，或从前端 JS Bundle/Sourcemap 提取隐藏端点。
3. **影子路由比对（`openapi_diff`）**：将网关与受控浏览器捕获的真实流量对比接口规范，定位未文档化的影子 API。
4. **防刷分覆盖账本（`EndpointRoleCoverage`）**：仅统计携带真实 `identity_role` 的有效网关请求（`unauth` 自动剥离全部认证头与 Cookie）；`nc-<16hex>` 负对照、未匹配 404 噪声与纯文本候选绝不虚增覆盖率。Agent 可随时调用 `list_untested_assets` 精准补齐未测 `(接口, 角色)` 单元格。
