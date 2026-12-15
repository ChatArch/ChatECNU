# ChatEnv 变量

ChatECNU 使用 ChatEnv 的 `ecnu` 类型，要求 `chatenv>=0.2.15,<0.3.0`。门户和校园网共用账号密码。门户 Cookie 和 CSRF 等会话数据由 ChatEnv 单独管理。

## 配置与会话

以下路径相对于 `$CHATARCH_HOME`，默认目录是 `~/.chatarch`。

| 选择方式 | 账号配置 | 门户会话 |
| --- | --- | --- |
| 省略配置名 | `envs/ECNU/.env` | `tokens/ECNU/default.json` |
| `-e campus` | `envs/ECNU/campus.env` | `tokens/ECNU/campus.json` |

`default` 是默认会话名。如果另有 `default.env`，门户命令会拒绝用 `-e default` 访问同一会话。访问活动配置时省略 `-e`，给独立配置取其他名称，例如 `campus`。

用 `chatenv list -t ecnu` 查看已有配置。需要新建命名配置时，运行 `chatenv new -t ecnu -i` 并按提示填写名称和账号信息。注意核对每个字段，直接回车可能保留当前配置的值。

`ecnu -e campus home login` 和 `ecnu home login -e campus` 都只选择本次命令的配置，不切换活动配置。命名配置只读取自身字段并应用字段默认值，缺少的凭据不会从活动配置或进程环境补齐。即使 `campus.env` 缺失，`ecnu home info -e campus` 仍可使用有效的同名会话。

所有校园网命令都可在 `net` 前加 `-e` 或 `--env`。`net login` 和 `net autologin` 还支持在子命令后加 `-e`、`--env` 或 `--profile`。前后指定不同的配置名会报错。

未指定配置名时，校园网命令优先使用进程环境中非空的同名变量，再读取活动配置和默认值。

## 变量

| 变量 | 用途 | 敏感 |
| --- | --- | --- |
| `ECNU_USERNAME` | 门户和校园网共用用户名 | 否 |
| `ECNU_PASSWORD` | 门户和校园网共用密码 | 是 |
| `ECNU_BASE_URL` | 门户基地址 | 否 |
| `ECNU_NETWORK_BASE_URL` | 校园网认证基地址，默认 `https://login.ecnu.edu.cn`，不同于门户管理地址 | 否 |
| `ECNU_NETWORK_AC_ID` | 校园网接入控制器 ID，取正整数，默认为 `1` | 否 |
| `ECNU_VISITOR_PASSWORD1` | 默认访客账号一密码 | 是 |
| `ECNU_VISITOR_PASSWORD2` | 默认访客账号二密码 | 是 |
| `ECNU_VISITOR_REMARK` | 默认访客备注 | 否 |

## 使用示例

```bash
ecnu home status
chatenv token status ECNU default
ecnu home status -e campus
chatenv token status ECNU campus
ecnu -e campus net check --json
ecnu net autologin -e campus -I
```

`chatenv token refresh ECNU campus` 使用 `campus.env` 的账号密码和 OCR 非交互登录，成功后由 ChatEnv 保存会话。默认会话用 `chatenv token refresh ECNU default` 刷新，凭据来自活动配置。如果门户要求短信验证或所有验证码候选均失败，自动刷新会停止。请改用对应配置的 `home login`。
