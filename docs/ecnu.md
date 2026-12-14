# ECNU 使用

ChatECNU 把 ECNU 相关能力分成三组：`home` 管门户，`net` 管校园网联网，`visitor` 管访客账号。

## 门户 {#portal}

门户登录建立供首页、用户信息和访客账号接口使用的会话。默认读取 ChatEnv 的 `envs/ECNU/.env`，会话保存在 `tokens/ECNU/default.json`。这两个路径都相对于 `$CHATARCH_HOME`，默认是 `~/.chatarch`。

```bash
ecnu home login -I
ecnu home info
```

`home login --json` 返回 `success` 和 `requires_sms`。有自动识别记录时，还会返回是否提前停止（`aborted`）、轮次（`rounds`）和尝试次数（`captcha_attempts`）。文本和 JSON 输出均不包含验证码候选或门户原始响应。

### 选择命名配置

例如，已在 [ChatEnv](chatenv.md) 配置 `campus` 时，用以下命令登录并核对门户返回的姓名。

```bash
ecnu home login -e campus -I
ecnu home info --env campus
```

`home login`、`info`、`status`、`user` 和 `logout` 都接受 `-e`、`--env` 或 `--profile`。也可沿用 `ecnu -e campus home login`。如果根命令和子命令指定不同配置，命令会报错。每次选择只影响当前命令。

### 判断会话是否可用

- `ecnu home status -e campus --json` 显示本地会话摘要，隐藏 Cookie 和 CSRF 值。记录存在并不保证门户仍接受它。
- `ecnu home info -e campus` 和 `ecnu home user -e campus` 向门户发起查询。只要会话有效，即使没有 `campus.env`，查询也可读取 `tokens/ECNU/campus.json`。查询不会创建或更新会话文件。
- 如果没有会话或门户重定向到登录页，按提示用同一配置重新登录。登录需要写入会话文件，写入失败会报错。
- `ecnu net check` 检查当前校园网的联网状态。此结果无法证明门户会话有效或配置中的密码正确。

### 验证码

自动识别需要安装 `ChatECNU[captcha]`。如门户要求短信验证码，按提示使用 `--sms-code`。手动验证码流程仍可通过隐藏的 `home login-init` 与 `home login --captcha` 使用。自动刷新流程见 [ChatEnv 变量](chatenv.md)。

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

## 校园网联网 {#network-login}

默认 `ECNU_NETWORK_BACKEND=python`：直接执行 SRun HTTP 协议，不运行 `auth_client`，不通过外部进程 argv 传密码。复用 ChatEnv 的 `ECNU_USERNAME` / `ECNU_PASSWORD` 及原生 `ECNU_NETWORK_BASE_URL` / `ECNU_NETWORK_AC_ID`；Python 仅在显式 `--setting-file` 时导入旧格式；登录/退出后重新检查实际在线状态，JSON 返回 `backend=python`。只有显式选择 `ECNU_NETWORK_BACKEND=binary` 才使用旧二进制，且登录仍需 `--allow-argv-password`；`--auth-client` / `ECNU_AUTH_CLIENT` 也仅作用于 binary。默认 Python 路径不需要 `net install`。

在 `net login`、`net autologin` 或 `net install` 后加 `-e`、`--env` 或 `--profile` 即可选择 ChatEnv 配置。所有校园网命令仍支持在 `net` 前使用 `-e` 或 `--env`，其中 `net check` 和 `net logout` 只支持这种写法。前后指定的配置名不一致时，命令会报错。

```bash
ecnu -e campus net check --json
ecnu net login -e campus -I
ecnu net autologin --env campus -I
# 需要退出校园网时单独运行下行命令
# ecnu -e campus net logout -I
```

单次运行 `ecnu net autologin --json -I` 时，返回的 `action` 为 `autologin`。已在线时会跳过登录，`skipped` 为 `true`。

新生成设置只有以下四个 TOML 字段，不含凭据：

```toml
host = "login.ecnu.edu.cn"
acid = 1
campus_url = ""
campus_postfix = ""
```

安装后 wrapper 会读取 installer 写入的 `ECNU_AUTH_SETTING_FILE`，并向 helper 传 `-c`。`--host` 接受主机名或 IPv4（可带端口，不含 scheme/path/userinfo）；`--ac-id` 为正整数。可用既有设置需要合法 TOML 和这四个字段。`--force --dry-run --json` 可预览备份/替换计划；确认后去掉 `--dry-run`。备份不会自动还原；系统 I/O 失败可能留下部分文件，可检查 JSON/路径后重试。

## 访客账号 {#visitor}

```bash
ecnu visitor list
ecnu visitor get --id 10256703
ecnu visitor create --remark GuestA --dry-run -I
ecnu visitor default -I
```

修改类命令支持 `--dry-run`。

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
