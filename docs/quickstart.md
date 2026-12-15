# 快速开始

## 安装

需要 Python 3.10 或更高版本。先激活目标虚拟环境，再用同一个解释器安装或升级并核对安装位置。

```bash
python --version
python -m pip install --upgrade ChatECNU
python -m pip show ChatECNU
```

需要验证码识别时安装：

```bash
python -m pip install --upgrade "ChatECNU[captcha]"
```

## 准备 ChatEnv

先用 `chatenv list -t ecnu` 查看已有配置。门户和校园网共用 `ECNU_USERNAME` 和 `ECNU_PASSWORD`。

- 设置活动配置时，运行 `chatenv init -t ecnu -i`。已有非交互输入时可用 `chatenv init -t ecnu -I` 禁用提示。
- 新建独立配置时，运行 `chatenv new -t ecnu -i`，按提示输入配置名（例如 `campus`）并核对每个字段。活动配置保持不变。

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

安装 ChatECNU 后即可使用原生 Python 客户端。`ecnu net check --json` 仅查询当前网络状态，无需密码。`ecnu net autologin -I` 使用活动配置检查一次，仅在确认离线时登录。

使用命名配置时，运行以下命令。

```bash
ecnu -e campus net check --json
ecnu net autologin -e campus -I
```

需要直接登录时使用 `ecnu net login -e campus -I`。认证地址和接入控制器 ID 分别由 `ECNU_NETWORK_BASE_URL` 和 `ECNU_NETWORK_AC_ID` 设置。详见[校园网联网](ecnu.md#network-login)。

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
