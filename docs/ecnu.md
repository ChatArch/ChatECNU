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

## 校园网联网 {#network-login}

ChatECNU 使用原生 Python 客户端直接访问 SRun 接口。账号和密码读取自 ChatEnv 的 `ECNU_USERNAME` 和 `ECNU_PASSWORD`。如需更改认证地址或接入控制器 ID，在同一配置中设置 `ECNU_NETWORK_BASE_URL` 和 `ECNU_NETWORK_AC_ID`。

用 `chatenv new -t ecnu -i` 创建命名配置，例如 `campus`。所有校园网命令都可在 `net` 前加 `-e` 或 `--env`。`net login` 和 `net autologin` 还支持在子命令后加 `-e`、`--env` 或 `--profile`。前后指定不同的配置名会报错。

| 命令 | 行为 |
| --- | --- |
| `ecnu -e campus net check --json` | 无需密码，查询本机校园网认证状态 |
| `ecnu net login -e campus -I` | 登录后检查是否已在线 |
| `ecnu net autologin --env campus -I` | 先检查状态，确认离线后才登录 |
| `ecnu -e campus net logout -I` | 退出后检查是否已离线 |

单次运行 `ecnu net autologin --json -I` 时，返回的 `action` 为 `autologin`。如果网络已在线，命令跳过登录并返回 `skipped=true`。跳过登录时没有验证所选配置的密码。仅需查询状态时，使用 `net check`。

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
