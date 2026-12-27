> Canonical HTML: https://pwnterm.sh/zh/docs/os-sandbox/ | Full index: https://pwnterm.sh/llms.txt

# OS 内核级沙箱：macOS Seatbelt 与 Linux bubblewrap

数字签名只能证明二进制出自某位签名者，无法防止第三方二进制插件内部的内存漏洞、后门或越界读取 `~/.ssh` 与 `~/.pwnterm/config.json`。PwnTerm（`internal/sandbox`）对所有 `entrypoint.type = "binary"` 插件以及 `request_mutator` 的动态签名脚本（`sandbox_js` / `sandbox_python`）实施**强制、默认拒绝（Default-Deny）的 OS 内核级沙箱隔离**。

## 跨平台内核沙箱后端矩阵

| 宿主机系统 | 内核隔离机制 | 底层执行原语 | 沙箱缺失或不支持时 |
| --- | --- | --- | --- |
| **macOS** | Apple Seatbelt (`sandbox(7)` SBPL 策略) | `/usr/bin/sandbox-exec -p <profile> -- <bin>` | **失败关闭（Fail-Closed）**，拒绝启动。 |
| **Linux** | User / Mount / PID / Network 命名空间 | `bwrap` (`bubblewrap`) | 预检 `bwrap` 与非特权 User Namespace，不可用即**失败关闭**。 |
| **Windows / 其他** | 无同级非特权默认拒绝内核沙箱 | *(无)* | **失败关闭**（`builtin`、`playbook`、`report`、`http-mcp` 不受影响）。 |

## 结构化防裸跑与默认拒绝权限边界

代码层通过 `LaunchModeSandboxedBinary` 彻底封死裸 `exec.Command` 启动路径；启动前对包路径与工作目录执行 `EvalSymlinks` 真实路径校验拦截软链接逃逸，并将 `HOME`/`TMPDIR` 重定向至插件私有目录，仅注入清单声明的 `env:VAR`（剥离全部内部变量与 `${ENV}` 代理密码）。

- **内核显式放行（ALLOWED）**：
  - 只读访问不可变插件包目录（`plugins/packages/<id>/<version>/`）及动态链接必需的系统库（`/usr/lib`、`/System/Library`、`/lib*`）；
  - 读写该插件专属 `0700` 私有工作/数据目录，并通过继承的 `stdio` 管道与主进程交换 JSON-RPC；
  - 仅在清单声明非空 `permissions.network` 且宿主代理未锁死时允许出网。
- **内核硬拦截（DENIED — 直接返回 `EPERM` / `EACCES` / `ENETUNREACH`）**：
  - 读取 `~/.pwnterm`（`config.json`、`platform.db`、`plugin-lock.json`、私钥与 `plugin-env`）；
  - 读取 `~/.ssh`、`~/.aws`、`~/.kube`、浏览器登录态或用户工作区/桌面目录；
  - 向私有目录以外的任何宿主机路径写入文件；
  - **macOS Seatbelt 额外约束**：显式禁止入口进程之外的 `process-fork` 与 `process-exec*`（杜绝弹 Shell），并按 `permissions.network` 精确过滤远端 TCP/UDP 端口；
  - **Linux `bubblewrap` 额外约束**：以 `--tmpfs /` 构建空白根并开启 `--unshare-pid --die-with-parent --new-session`（操作员真实 `$HOME` 在挂载命名空间内根本不存在）；未声明网络时附加 `--unshare-net` 彻底断网。

## 与出口代理熔断器的联动

当操作员开启全局 `/proxy` 锁定、固定会话代理或为当前任务绑定了命名 `ProxyProfile` 时，**所有声明了 `permissions.network` 的沙箱二进制插件在预检阶段直接拒绝启动**，防止原生二进制绕过回环代理直连泄露真实 IP；而无网络权限的离线沙箱插件已被内核剥夺网卡，在代理锁定期间仍可安全调用。

> [!TIP]
> 在 Ubuntu 23.10+（启用 `apparmor_restrict_unprivileged_userns`）上，安装官方 `apt install bubblewrap`（自带 `/etc/apparmor.d/bwrap`）并用 `pwnterm plugin doctor <id>` 即可确认沙箱就绪。
