# 接口树

## 包结构

```text
chatecnu
├── cli.main                 # Click 入口；安装后提供 ecnu 与兼容别名 chatecnu
├── config.ECNUConfig        # ChatEnv ecnu 类型
├── ecnu.session_tokens      # ECNU 门户会话的 ChatEnv token-store adapter
├── network_auth             # 校园网凭据与结果类型
├── network_http             # 原生 Python 校园网客户端
├── network_protocol         # SRun 协议实现
├── network_interface        # macOS 网络接口工具
├── network_watch            # macOS 定时自动重登
└── ecnu.portal              # ECNU 门户客户端
```

## 命令到 Python 映射

| Python 接口 | 命令行映射 |
| --- | --- |
| `chatstyle.add_tree_option()` | `ecnu --tree` / `ecnu --tree-brief` |
| `PortalClient.login_init()` | `ecnu home login-init`（隐藏） |
| `PortalClient.login()` / `login_auto()` | `ecnu home login` |
| `PortalClient.session_storage_status()` | `ecnu home status` |
| `PortalClient.logout()` | `ecnu home logout` |
| `PortalClient.home_summary()` | `ecnu home info` |
| `PortalClient.user_info()` | `ecnu home user` |
| `PortalClient.auth_logs()` / `detail_logs()` | `ecnu debug ...`（隐藏） |
| `PythonNetworkAuthClient.check()` | `ecnu net check` |
| `PythonNetworkAuthClient.login()` | `ecnu net login` |
| `PythonNetworkAuthClient.logout()` / `logout_current()` | `ecnu net logout` |
| `PythonNetworkAuthClient.ensure_login()` | `ecnu net autologin` |
| `PortalClient.list_visitors()` | `ecnu visitor list` |
| `PortalClient.get_visitor()` | `ecnu visitor get` |
| `PortalClient.create_visitor()` | `ecnu visitor create` |
| `PortalClient.update_visitor()` | `ecnu visitor update` |
| `PortalClient.delete_visitor()` | `ecnu visitor delete` |

## 校园网 Python API

`check()` 查询当前校园网连接，无需传入凭据。先看 `success` 判断查询是否成功，再看 `online` 判断是否在线。

```python
from chatecnu.network_http import PythonNetworkAuthClient

client = PythonNetworkAuthClient("https://login.ecnu.edu.cn", acid=1)
try:
    result = client.check()
    print(result.success, result.online)
finally:
    client.session.close()
```

`login()` 和 `ensure_login()` 接收 `chatecnu.network_auth.NetworkAuthCredentials`。各操作返回 `NetworkAuthResult`。命令行的 `net autologin` 调用 Python 的 `ensure_login()`，已在线时 `skipped` 为 `True`。

## ChatEnv 接口

完整变量说明见 [ChatEnv 变量](chatenv.md)。稳定敏感字段由 ChatEnv profile 管理；门户 Cookie/CSRF 会话状态由 ChatEnv token-store 管理，命令输出只显示安全摘要。

`ecnu net autologin` 的服务选项分别调用 `chatecnu.network_watch.install_service()`、`service_status()` 和 `uninstall_service()`。每次检查都从 ChatEnv 重新加载凭据。
