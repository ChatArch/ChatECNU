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

All network commands accept `-e` or `--env` before `net`. You can also place `-e`, `--env`, or `--profile` after `net login` and `net autologin`. Conflicting profile names cause an error.

Without a profile name, network commands use nonempty process environment values first, followed by the active configuration and schema defaults.

## Variables

| Variable | Purpose | Sensitive |
| --- | --- | --- |
| `ECNU_USERNAME` | Shared portal and network username | No |
| `ECNU_PASSWORD` | Shared portal and network password | Yes |
| `ECNU_BASE_URL` | Portal base URL | No |
| `ECNU_NETWORK_BASE_URL` | Network authentication URL, defaults to `https://login.ecnu.edu.cn` | No |
| `ECNU_NETWORK_AC_ID` | Network access controller ID, a positive integer that defaults to `1` | No |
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
