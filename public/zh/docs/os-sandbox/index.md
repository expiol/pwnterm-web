> Canonical HTML: https://pwnterm.sh/zh/docs/os-sandbox/ | Full index: https://pwnterm.sh/llms.txt

# OS 内核级沙箱：macOS Seatbelt 与 Linux bubblewrap

当你加载一个由编译型二进制作为入口（`entrypoint.type = "binary"`）的第三方 `stdio-mcp` 或 `c2-adapter` 插件时，Ed25519 数字签名只能证明“这个二进制确实出自某个签名者”，却无法保证该二进制内部没有内存漏洞、供应链后门或越界文件读取行为。一旦没有操作系统内核级隔离，插件进程便能轻易偷读 `~/.ssh/id_ed25519`、窃取 `~/.pwnterm/config.json` 里的模型密钥，或直接发起 TCP 连接绕过你锁定的 SOCKS5 代理。

自 `v3.4` 起（`internal/sandbox` + `internal/plugin/sandboxexec.go`），PwnTerm 对所有 `entrypoint.type = "binary"` 插件实施**强制、默认拒绝（Default-Deny）的 OS 内核级沙箱隔离**。

## 结构化防裸跑保证 (`LaunchModeSandboxedBinary`)

在代码结构层面，PwnTerm 彻底封死了直接 `exec.Command(binaryPath)` 裸跑二进制插件的路径：

- 无论是只读 MCP 启动器（`mcplauncher`）还是 C2 进程执行器（`ProcessRunner`），只要遇到 `entrypoint.type = "binary"`，都只能通过 `SandboxArgv`（`LaunchModeSandboxedBinary`）构造受控沙箱进程。
- 启动前对插件包目录、二进制入口与私有工作目录执行真实路径规范化（`filepath.EvalSymlinks`），一旦检测到指向包目录之外的软链接逃逸立即拒绝启动。
- **纯净最小环境变量**：子进程仅获得基础区域设置及 `permissions.secrets` 显式声明的 `env:VAR`；`HOME` 与 `TMPDIR` 全部重定向至该插件的私有临时目录；所有 PwnTerm 内部控制变量与 `${ENV}` 代理密码全部预先剥离。

## 跨平台内核沙箱后端矩阵

| 宿主机系统 | 内核隔离机制 | 底层调用原语 | 沙箱不可用时的行为 |
| --- | --- | --- | --- |
| **macOS** | Apple Seatbelt (`sandbox(7)` SBPL 内核策略) | `/usr/bin/sandbox-exec -p <profile> -- <bin>` | **失败关闭（Fail-Closed）**，拒绝启动该二进制。 |
| **Linux** | User / Mount / PID / Network 命名空间隔离 | `bwrap` (`bubblewrap`) | 预检探测 `bwrap` 与非特权 User Namespace；被系统禁用或缺失时**立即失败关闭**。 |
| **Windows / 其他** | 无同级非特权默认拒绝内核沙箱 | *(无)* | **失败关闭**（拒绝运行 `binary` 插件；`builtin`、`playbook`、`report`、`http-mcp` 正常可用）。 |

## 默认拒绝沙箱的权限边界图

```text
┌───────────────────────────────────────────────────────────────────────────┐
│              沙箱内的插件二进制进程 (entrypoint.type = binary)            │
│                                                                           │
│  内核显式放行 (ALLOWED)：                                                 │
│   ✓ 只读访问不可变插件包目录 (plugins/packages/<id>/<version>/)           │
│   ✓ 只读访问系统动态链接库 (/usr/lib、/System/Library、/lib* 等)          │
│   ✓ 读写访问该插件专属私有工作/数据目录 (0700 独立隔离目录)               │
│   ✓ 通过继承的标准输入输出管道 (stdio) 与 PwnTerm 主进程交换 JSON-RPC     │
│   ✓ 仅当清单声明了非空 `permissions.network` 且宿主代理未锁死时才允许出网 │
│     （macOS 精确过滤目标 TCP/UDP 端口；Linux 未声明网络时彻底断网隔离）   │
│                                                                           │
│  内核级硬拦截 (DENIED — 直接返回 EPERM / EACCES / ENETUNREACH)：          │
│   ✗ 读取 ~/.pwnterm（config.json、platform.db、plugin-lock、签名私钥）    │
│   ✗ 读取 ~/.ssh、~/.aws、~/.kube、浏览器登录态或用户桌面/文档目录         │
│   ✗ 向私有工作目录以外的任何宿主机路径写入文件                            │
│   ✗ 派生子进程或外部 Shell（macOS Seatbelt 禁止 process-fork / 子 exec）  │
│   ✗ 未声明 `permissions.network` 时创建任何外部网络套接字                 │
└───────────────────────────────────────────────────────────────────────────┘
```

### macOS Seatbelt 实现细节 (`internal/sandbox/seatbelt.go`)

在 macOS 上，每次启动都会动态编译一份最小化的 SBPL 沙箱策略：

- 以 `(version 1) (deny default)` 默认全拒起步。
- 仅对动态链接必需的系统只读目录及规范化后的插件包目录授予 `file-read*`。
- 显式封锁操作员主目录、`~/.pwnterm`、`~/.ssh`、钥匙串与系统临时套接字，仅对该插件专属私有工作目录（及声明 `pluginData: true` 时的数据目录）开放 `file-read*` 与 `file-write*`。
- **封禁子进程派生**：禁止入口程序之外的 `process-fork` 与 `process-exec*`，即使插件二进制存在命令注入漏洞也无法弹起 `/bin/sh` 或调用系统 `curl`。
- **端口级网络白名单**：若 `permissions.network` 为空则完全禁止 `network*`；若声明了 `host:port`，Seatbelt 仅放行指向对应远端 TCP/UDP 端口的出站连接。

### Linux `bubblewrap` 实现细节 (`internal/sandbox/bwrap.go`)

在 Linux 上（已在 Ubuntu 24.04 CI 实机验证）：

- 使用 `--tmpfs /` 构建全新空白根文件系统，仅将 `/usr`、`/lib`、`/lib64`、CA 证书等系统运行库以 `--ro-bind` **只读挂载**，并开启 `--unshare-pid --die-with-parent --new-session`（主进程退出时内核保证同组进程立即消亡）。
- 插件包目录以 `--ro-bind` 只读挂载，插件私有工作目录以 `--bind` 读写挂载——**操作员真实的 `$HOME`、`~/.pwnterm`、`~/.ssh` 与代码仓库在沙箱挂载命名空间里根本不存在**。
- 当 `permissions.network` 为空时附加 `--unshare-net`，赋予进程完全断网的独立网络命名空间。

## 与宿主机代理熔断器的联动保护

内核沙箱与 PwnTerm 出口代理熔断器严格协同：当操作员开启了全局 `/proxy` 锁定、固定了会话代理，或当前任务绑定了命名 `ProxyProfile` 时，**所有声明了 `permissions.network` 的沙箱二进制插件会在预检阶段直接拒绝启动**，防止沙箱内原生二进制绕过回环代理直连外网；而纯离线沙箱二进制插件（无网络权限）由于已被内核剥夺网卡能力，在代理熔断锁定期间依然可安全调用。

> [!TIP]
> 在 Ubuntu 23.10+ 等启用了 `apparmor_restrict_unprivileged_userns` 的 Linux 发行版上，运行 `pwnterm plugin doctor <id>` 可一键检测沙箱就绪状态；安装系统官方 `apt install bubblewrap` 包（自带 `/etc/apparmor.d/bwrap` 配置）即可正常启用非特权沙箱。
