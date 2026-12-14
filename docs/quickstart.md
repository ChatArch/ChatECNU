# 快速开始

## 安装

```bash
pip install ChatECNU
```

需要验证码识别时安装：

```bash
pip install "ChatECNU[captcha]"
```

### 显式准备校园网工具

`pip install` 不会改用户文件。默认 Python 后端无需安装 auth_client；下面的显式离线安装器只准备 Linux x86_64 binary 兼容后端：

```bash
ecnu net install --dry-run --json
ecnu net install --json
# 只更新指定 ChatEnv profile，不激活它：
ecnu net install --profile campus --json
# 新配置可定制认证端点；不要传账号、密码或 token：
ecnu net install --host login.ecnu.edu.cn --ac-id 1 --campus-url "" --campus-postfix ""
```

实体默认在 `$CHATARCH_HOME/chatecnu/`（未设置时 `~/.chatarch/chatecnu/`）：`bin/auth_client`、`config/auth-setting.toml`；兼容入口为 `~/.local/bin/auth_client`、`~/.auth-setting` 薄链接。既有可用 legacy 文件会原样保留并被选用，不迁移、不覆盖；重复安装不重写。端点选项只影响新生成的设置；修改既有设置须显式 `--force`。替换前原文件/链接备份到 `chatecnu/backups/<id>/`，未知链接目标不修改；目录冲突始终失败。

`--dry-run` 连目录和 ChatEnv profile 都不创建；`--json` 回读路径、来源与动作，不输出 profile 值。只通过 EnvStore 更新 `ECNU_AUTH_CLIENT` / `ECNU_AUTH_SETTING_FILE`，保留凭据和其他值。安装器不登录、不重启、不安装 daemon、无下载；Mac、Windows、Linux ARM 在写入前失败（包括 dry-run）。

## 准备 ChatEnv

ChatECNU 的 ChatEnv 类型是 `ecnu`。需要交互填写账号密码时，使用 `chatenv init -t ecnu -i`。下方的 `-I` 表示非交互初始化。

```bash
chatenv list
chatenv init -t ecnu -I
```

常用变量：

```text
ECNU_USERNAME=你的学号或账号
ECNU_PASSWORD=你的密码
```

完整变量见 [ChatEnv 变量](chatenv.md)。

## CLI 最小验证

```bash
ecnu --version
ecnu --tree
ecnu --tree-brief
```

## 门户最小验证

默认使用 ChatEnv 的 `~/.chatarch/envs/ECNU/.env`。登录后，核对 `home info` 返回的姓名。

```bash
ecnu home login -i
ecnu home info
```

如果已有命名配置 `campus`，改用以下两条命令。活动配置保持不变。

```bash
ecnu home login -e campus
ecnu home info -e campus
```

`ecnu home status -e campus` 仅查看本地会话摘要。详见[门户会话验证](ecnu.md#portal)。

## 校园网最小验证

```bash
ecnu net check --json
ecnu net autologin -I
```

用命名配置 `campus` 检查并按需登录时，运行 `ecnu net autologin -e campus -I`。只检查联网状态时，运行 `ecnu -e campus net check --json`。

默认 `ECNU_NETWORK_BACKEND=python`：直接执行 SRun HTTP 协议，不运行 `auth_client`，不通过外部进程 argv 传密码。复用 ChatEnv 的 `ECNU_USERNAME` / `ECNU_PASSWORD` 及原生 `ECNU_NETWORK_BASE_URL` / `ECNU_NETWORK_AC_ID`；Python 仅在显式 `--setting-file` 时导入旧格式；登录/退出后重新检查实际在线状态，JSON 返回 `backend=python`。只有显式选择 `ECNU_NETWORK_BACKEND=binary` 才使用旧二进制，且登录仍需 `--allow-argv-password`；`--auth-client` / `ECNU_AUTH_CLIENT` 也仅作用于 binary。默认 Python 路径不需要 `net install`。

## macOS 定时自动重登

`chatecnu net autologin` 与 `ecnu net autologin` 等效。直接运行只检查一次，已在线时跳过登录。需要定时检查时，加上 `--install-service` 安装当前用户的 LaunchAgent。

```bash
# 只预览，不写配置或启动任务
ecnu net autologin --install-service --interval 60 --dry-run --json
# 安装并启动当前用户 LaunchAgent
ecnu net autologin --install-service --interval 60
# 查看服务与最近一次检测结果
ecnu net autologin --service-status --json
# 停止并卸载任务，保留 ChatEnv 配置
ecnu net autologin --uninstall-service
```

服务遵循 macOS 当前系统路由。系统选择哪张网卡，检测、登录和自动重登就使用哪张网卡；CLI 不保存或指定网卡。`--probe-url` 默认使用 `https://www.baidu.com/`，通过 HTTPS 检测外网，不依赖 ICMP ping。

服务每隔 `--interval` 秒（默认 60）运行一次，调用 `python -m chatecnu net autologin`。只有连续两次外网检测失败且校园网明确返回未认证时，服务才尝试登录。如果认证状态未知、已认证但外网故障或缺少 ChatEnv 凭据，服务会跳过登录。重试间隔至少五分钟，检测加锁以防并发。

安装服务前先用 `chatenv` 配置 ECNU 账号。服务每次检查时从选定的 ChatEnv 配置读取 `ECNU_USERNAME` 和 `ECNU_PASSWORD`，省略 `-e` 时使用活动配置。服务本身不保存账号或密码。

配置与状态在 `$CHATARCH_HOME/chatecnu/wifi-autologin/`，任务文件在 `~/Library/LaunchAgents/com.chatarch.ecnu.wifi-autologin.plist`。重装会备份旧配置与任务文件，旧服务配置中的账号快照会被清除。服务运行在这台 Mac 上，关机、休眠或退出用户会话期间不检测。
