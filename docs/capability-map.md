# 能力地图

## 当前能力

| 能力 | 状态 | 入口 | 边界 |
| --- | --- | --- | --- |
| 门户登录 | 已实现 | `ecnu home login` | 建立 ECNU Web/API 会话 |
| 门户读取 | 已实现 | `ecnu home info/status/user` | `status` 只读本地摘要，`info` 和 `user` 使用已有会话查询门户，不回写会话 |
| 访客账号 | 已实现 | `ecnu visitor ...` | 修改类命令支持 `--dry-run` |
| 校园网在线检查 | 已实现 | `ecnu net check` | 无需密码，查询当前网络会话 |
| 校园网联网 | 已实现 | `ecnu net login/logout/autologin` | 原生 Python 客户端直接访问 SRun 接口 |
| 定时自动重登 | 已实现（macOS） | `ecnu net autologin --install-service` | 当前用户的 LaunchAgent，通过 `--service-status` 查询 |
| ChatEnv 配置 | 已实现 | `chatenv new -t ecnu -i` | 创建命名配置，保留活动配置 |

## 边界

- `home` 管理门户会话，`net` 管理本机校园网接入。两者共用 ChatEnv 凭据，登录状态分别验证。
- `net autologin` 已在线时跳过登录，无法据此验证密码。需要检查现有连接时，使用 `net check`。
- `ECNU_NETWORK_BASE_URL` 和 `ECNU_NETWORK_AC_ID` 分别设置校园网认证地址和接入控制器 ID。详见 [ChatEnv 变量](chatenv.md)。
- 门户默认使用 `envs/ECNU/.env`。命名配置只读取自身凭据。Cookie 和 CSRF 等门户会话数据单独保存在 `tokens/ECNU/<profile>.json`。

## 验证入口

```bash
python -m pytest -q
mkdocs build --strict
ecnu net check --json
```
