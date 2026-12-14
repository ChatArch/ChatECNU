# Capability Map

## Current Capabilities

| Capability | Status | Entry | Boundary |
| --- | --- | --- | --- |
| Portal login | Implemented | `ecnu home login` | Creates an ECNU Web/API session |
| Portal reads | Implemented | `ecnu home info/status/user` | `status` shows local metadata. `info` and `user` query the portal without rewriting the session. |
| Visitor accounts | Implemented | `ecnu visitor ...` | Mutation commands support `--dry-run` |
| Network check | Implemented | `ecnu net check` | Checks the current connection without a password |
| Campus network access | Implemented | `ecnu net login/logout/autologin` | Native Python client for the SRun API |
| Scheduled automatic login | Implemented (macOS) | `ecnu net autologin --install-service` | Per-user LaunchAgent with `--service-status` |
| ChatEnv profiles | Implemented | `chatenv new -t ecnu -i` | Creates a named profile without changing the active profile |

## Boundaries

- `home` manages the portal session. `net` manages access to the campus network. They share ChatEnv credentials and verify each session separately.
- `net autologin` skips login if the network is already online, so a skipped login cannot verify the password. Use `net check` to inspect the current connection.
- `ECNU_NETWORK_BASE_URL` and `ECNU_NETWORK_AC_ID` configure the network authentication endpoint and access controller ID. See [ChatEnv Variables](chatenv.md).
- The portal defaults to `envs/ECNU/.env`. Named profiles use only their own credentials. ChatEnv stores portal cookies and CSRF data separately in `tokens/ECNU/<profile>.json`.

## Verification Entry Points

```bash
python -m pytest -q
mkdocs build --strict
ecnu net check --json
```
