# ChatEnv Variables

ChatECNU uses the ChatEnv type `ecnu` and requires `chatenv>=0.2.15,<0.3.0`. The portal and campus network share a username and password. ChatEnv stores cookies and CSRF data separately from credentials.

## Profiles and sessions

Paths are relative to `$CHATARCH_HOME`, which defaults to `~/.chatarch`.

| Selection | Account configuration | Portal session |
| --- | --- | --- |
| Omit the profile name | `envs/ECNU/.env` | `tokens/ECNU/default.json` |
| `-e campus` | `envs/ECNU/campus.env` | `tokens/ECNU/campus.json` |

`default` names the default session. When a separate `default.env` exists, portal commands reject `-e default` to avoid sharing that session. Omit `-e` for the active configuration and choose a distinct name such as `campus` for a separate profile.

List existing profiles with `chatenv list -t ecnu`. To create a named profile, run `chatenv new -t ecnu -i` and enter the profile name and account details when prompted. Check each field because pressing Enter can retain values from the current configuration.

`ecnu -e campus home login` and `ecnu home login -e campus` select a profile for one command and leave the active profile unchanged. Named profiles use only their own fields and schema defaults. Missing credentials stay unset even if the active profile or process environment supplies them. If `campus.env` is absent, `ecnu home info -e campus` can still use a valid session for `campus`.

Use `-e`, `--env`, or `--profile` after `net login`, `net autologin`, or `net install` to select a ChatEnv profile. All network commands still accept `-e` or `--env` before `net`. For `net check` and `net logout`, use only that root position. Conflicting profile names cause an error.

`ecnu net install` updates only `ECNU_AUTH_CLIENT` and `ECNU_AUTH_SETTING_FILE` through EnvStore, retaining every other stored value. Without `-e`, it updates the active `envs/ECNU/.env`; with `ecnu -e campus net install`, only `envs/ECNU/campus.env` changes and the active file stays untouched. Process credentials are not backfilled. `--dry-run` performs no profile writes. The hidden `--env-file` override is not accepted by the installer.

## Variables

| Variable | Purpose | Sensitive |
| --- | --- | --- |
| `ECNU_USERNAME` | Shared portal and network username | No |
| `ECNU_PASSWORD` | Shared portal and network password | Yes |
| `ECNU_BASE_URL` | Portal base URL | No |
| `ECNU_NETWORK_BASE_URL` | Network portal base URL; default `https://login.ecnu.edu.cn` | No |
| `ECNU_NETWORK_AC_ID` | Network AC ID; default `1` | No |
| `ECNU_NETWORK_BACKEND` | `python` (default) or explicit `binary` compatibility | No |
| `ECNU_AUTH_CLIENT` | Binary-backend executable override | No |
| `ECNU_AUTH_SETTING_FILE` | Binary backend setting file; ignored by default Python | No |
| `ECNU_VISITOR_PASSWORD1` | First default visitor password | Yes |
| `ECNU_VISITOR_PASSWORD2` | Second default visitor password | Yes |
| `ECNU_VISITOR_REMARK` | Default visitor remark | No |

## Examples

```bash
ecnu home status
chatenv token status ECNU default
ecnu home status -e campus
chatenv token status ECNU campus
ecnu -e campus net check --json
ecnu net autologin -e campus -I
```

`chatenv token refresh ECNU campus` uses the credentials in `campus.env` for non-interactive OCR login. ChatEnv saves the session on success. To refresh the default session with the active configuration, run `chatenv token refresh ECNU default`. If the portal requires SMS verification or rejects all CAPTCHA candidates, automatic refresh stops. Use `home login` for the same profile.
