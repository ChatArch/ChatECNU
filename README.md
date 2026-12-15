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

需要 Python 3.10 或更高版本。激活目标虚拟环境后，使用该环境的 Python 安装或升级。

```bash
python -m pip install --upgrade ChatECNU
ecnu --version
```

如需验证码识别能力：

```bash
python -m pip install --upgrade "ChatECNU[captcha]"
```

### 配置账号

使用 `chatenv init -t ecnu -i` 设置活动账号。若要单独保存另一个账号，运行 `chatenv new -t ecnu -i`，按提示填写配置名和账号信息。下文用 `campus` 演示命名配置。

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
│   ├── autologin [--env ENV-PROFILE] [--install-service] [--uninstall-service] [--service-status] [--interval INTERVAL] [--probe-url PROBE-URL] [--dry-run] [--username USERNAME] [--password PASSWORD] [--json] [--interactive]  # 离线时登录。
│   ├── check [--json]  # 检查在线状态。
│   ├── login [--env ENV-PROFILE] [--username USERNAME] [--password PASSWORD] [--json] [--interactive]  # 登录。
│   └── logout [--username USERNAME] [--json] [--interactive]  # 退出校园网。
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

ChatECNU 使用原生 Python 客户端直接访问 SRun 接口。账号和密码读取自 ChatEnv 的 `ECNU_USERNAME` 和 `ECNU_PASSWORD`。如需更改认证地址或接入控制器 ID，在同一配置中设置 `ECNU_NETWORK_BASE_URL` 和 `ECNU_NETWORK_AC_ID`。

所有校园网命令都可在 `net` 前加 `-e` 或 `--env`。`net login` 和 `net autologin` 还支持在子命令后加 `-e`、`--env` 或 `--profile`。前后指定不同的配置名会报错。

| 操作 | 命令 |
| --- | --- |
| 只检查在线状态 | `ecnu -e campus net check --json` |
| 登录 | `ecnu net login -e campus -I` |
| 仅在离线时登录 | `ecnu net autologin -e campus -I` |
| 退出 | `ecnu -e campus net logout -I` |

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
