# ChatECNU

ChatECNU 是 ECNU 门户与校园网联网工具包。安装包名仍是 `ChatECNU`，日常命令主推 `ecnu`。
`chatecnu` 安装命令作为兼容别名保留；两个入口共享同一 Click 对象，命令树固定以规范名 `ecnu` 为根。

## 文档入口

| 任务 | 链接 |
| --- | --- |
| 安装和最小验证 | https://arch.gh.wzhecnu.cn/ChatECNU/quickstart/ |
| 命令树 | https://arch.gh.wzhecnu.cn/ChatECNU/cli-tree/ |
| ChatEnv 变量 | https://arch.gh.wzhecnu.cn/ChatECNU/chatenv/ |
| ECNU 使用 | https://arch.gh.wzhecnu.cn/ChatECNU/ecnu/ |

## 安装

```bash
pip install ChatECNU
```

如需验证码识别能力：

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

## 命令结构

ChatECNU 的命令面可用 `ecnu --tree` 从当前 Click 注册表直接回读，默认包含参数签名；`ecnu --tree-brief` 保留命令节点和说明，但省略参数签名：

```text
ecnu
├── --help  # Show this message and exit.
├── --version  # Show the version and exit.
├── --tree  # Print the registered CLI tree and exit.
├── --tree-brief  # Print the registered CLI tree without parameter signatures and exit.
├── --env ENV-PROFILE  # ChatEnv 配置名。
├── home  # ECNU 门户。
│   ├── info [--env ENV-PROFILE] [--json]  # 门户首页摘要。
│   ├── login [--env ENV-PROFILE] [--username USERNAME] [--password PASSWORD] [--sms-code SMS-CODE] [--json] [--interactive]  # 登录门户。
│   ├── logout [--env ENV-PROFILE] [--json]  # 退出门户会话。
│   ├── status [--env ENV-PROFILE] [--json]  # 门户会话状态。
│   └── user [--env ENV-PROFILE] [--json]  # 门户用户信息。
├── net  # 校园网联网。
│   ├── autologin [--env ENV-PROFILE] [--install-service] [--uninstall-service] [--service-status] [--interval INTERVAL] [--probe-url PROBE-URL] [--dry-run] [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--username USERNAME] [--password PASSWORD] [--allow-argv-password] [--json] [--interactive]  # 离线时登录。
│   ├── check [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--json]  # 检查在线状态。
│   ├── install [--env ENV-PROFILE] [--host HOST] [--ac-id AC-ID] [--campus-url CAMPUS-URL] [--campus-postfix CAMPUS-POSTFIX] [--force] [--dry-run] [--json]  # 离线准备联网工具与设置，不登录。
│   ├── login [--env ENV-PROFILE] [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--username USERNAME] [--password PASSWORD] [--allow-argv-password] [--json] [--interactive]  # 登录。
│   └── logout [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--username USERNAME] [--json] [--interactive]  # 退出校园网。
└── visitor  # 访客账号。
    ├── create [--remark REMARK] [--dry-run] [--json] [--interactive]  # 创建访客账号。
    ├── default [--password1 PASSWORD1] [--password2 PASSWORD2] [--remark REMARK] [--json] [--interactive]  # 维护默认访客账号。
    ├── delete [--id VISITOR-ID] [--dry-run] [--json] [--interactive]  # 删除访客账号。
    ├── get [--id VISITOR-ID] [--account ACCOUNT] [--json]  # 查询访客账号。
    ├── list [--json]  # 列出访客账号。
    └── update [--id VISITOR-ID] [--remark REMARK] [--password PASSWORD] [--dry-run] [--json] [--interactive]  # 更新访客备注和密码。
```

### 门户登录与查询

默认读取 ChatEnv 的 `~/.chatarch/envs/ECNU/.env`。已配置账号后，运行 `ecnu home login` 登录，再用 `ecnu home info` 核对姓名。

如需使用已有的命名配置 `campus`，每条命令都指定同一配置。选择只对本次命令生效。

```bash
ecnu home login -e campus
ecnu home info -e campus
ecnu home status --env campus
ecnu home user --profile campus
ecnu home logout -e campus
```

`chatecnu -e campus home login` 与 `chatecnu home login -e campus` 等效。命名配置缺少凭据时，不会借用活动配置或进程环境的账号密码。

`home status` 只显示本机会话摘要。用 `home info` 或 `home user` 向门户验证会话，这两项查询不会写入 `~/.chatarch/tokens/ECNU/<profile>.json`。会话缺失或失效时，请用同一配置重新登录。登录需要写入会话。

### 校园网联网

在 `net login`、`net autologin` 或 `net install` 后加 `-e`、`--env` 或 `--profile` 即可选择 ChatEnv 配置。所有校园网命令仍支持在 `net` 前使用 `-e` 或 `--env`，其中 `net check` 和 `net logout` 只支持这种写法。前后指定的配置名不一致时，命令会报错。

```bash
ecnu -e campus net check --json
ecnu net login -e campus -I
ecnu net autologin --env campus -I
# 需要退出校园网时单独运行下行命令
# ecnu -e campus net logout -I
```

默认 `ECNU_NETWORK_BACKEND=python`：直接执行 SRun HTTP 协议，不运行 `auth_client`，不通过外部进程 argv 传密码。复用 ChatEnv 的 `ECNU_USERNAME` / `ECNU_PASSWORD` 及原生 `ECNU_NETWORK_BASE_URL` / `ECNU_NETWORK_AC_ID`；Python 仅在显式 `--setting-file` 时导入旧格式；登录/退出后重新检查实际在线状态，JSON 返回 `backend=python`。只有显式选择 `ECNU_NETWORK_BACKEND=binary` 才使用旧二进制，且登录仍需 `--allow-argv-password`；`--auth-client` / `ECNU_AUTH_CLIENT` 也仅作用于 binary。默认 Python 路径不需要 `net install`。

敏感值（密码、Cookie、短信码、会话）不要打印或提交。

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
