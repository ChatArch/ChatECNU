# Interface Tree

## Package Structure

```text
chatecnu
├── cli.main                 # Click entrypoint; installs ecnu and the chatecnu compatibility alias
├── config.ECNUConfig        # ChatEnv ecnu type
├── ecnu.session_tokens      # ChatEnv token-store adapter for ECNU portal sessions
├── network_auth             # Campus network credential and result types
├── network_http             # Native Python network client
├── network_protocol         # SRun protocol implementation
├── network_interface        # macOS network interface utilities
├── network_watch            # Scheduled automatic login on macOS
└── ecnu.portal              # ECNU portal client
```

## Command to Python Mapping

| Python API | Command mapping |
| --- | --- |
| `chatstyle.add_tree_option()` | `ecnu --tree` / `ecnu --tree-brief` |
| `PortalClient.login_init()` | `ecnu home login-init` (hidden) |
| `PortalClient.login()` / `login_auto()` | `ecnu home login` |
| `PortalClient.session_storage_status()` | `ecnu home status` |
| `PortalClient.logout()` | `ecnu home logout` |
| `PortalClient.home_summary()` | `ecnu home info` |
| `PortalClient.user_info()` | `ecnu home user` |
| `PortalClient.auth_logs()` / `detail_logs()` | `ecnu debug ...` (hidden) |
| `PythonNetworkAuthClient.check()` | `ecnu net check` |
| `PythonNetworkAuthClient.login()` | `ecnu net login` |
| `PythonNetworkAuthClient.logout()` / `logout_current()` | `ecnu net logout` |
| `PythonNetworkAuthClient.ensure_login()` | `ecnu net autologin` |
| `PortalClient.list_visitors()` | `ecnu visitor list` |
| `PortalClient.get_visitor()` | `ecnu visitor get` |
| `PortalClient.create_visitor()` | `ecnu visitor create` |
| `PortalClient.update_visitor()` | `ecnu visitor update` |
| `PortalClient.delete_visitor()` | `ecnu visitor delete` |

## Campus network Python API

`check()` queries the current campus network connection without credentials. Inspect `success` first to confirm that the query succeeded, then use `online` to determine the connection state.

```python
from chatecnu.network_http import PythonNetworkAuthClient

client = PythonNetworkAuthClient("https://login.ecnu.edu.cn", acid=1)
try:
    result = client.check()
    print(result.success, result.online)
finally:
    client.session.close()
```

`login()` and `ensure_login()` accept `chatecnu.network_auth.NetworkAuthCredentials`. Each operation returns a `NetworkAuthResult`. The CLI calls `ensure_login()` for `net autologin` and sets `skipped` to `True` if the network is already online.

## ChatEnv Interface

See [ChatEnv Variables](chatenv.md) for the full schema. Stable sensitive fields are managed by ChatEnv profiles; portal cookie/CSRF session state is managed by ChatEnv's token store, and command output shows only safe metadata.

`chatecnu.network_watch.install_service()` / `service_status()` / `uninstall_service()` implement the service options for `ecnu net autologin`. Each check reloads credentials from ChatEnv.
