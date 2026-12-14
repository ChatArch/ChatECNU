# ECNU Usage

ChatECNU splits ECNU capabilities into three groups: `home` for portal access, `net` for campus-network access, and `visitor` for visitor accounts.

## Portal {#portal}

Portal login creates a session for the home summary, user information, and visitor accounts. ChatEnv reads `envs/ECNU/.env` by default and stores the session in `tokens/ECNU/default.json`. Both paths are relative to `$CHATARCH_HOME`, which defaults to `~/.chatarch`.

```bash
ecnu home login -I
ecnu home info
```

`home login --json` returns `success` and `requires_sms`. With automatic recognition attempts, it also reports `aborted`, `rounds`, and `captcha_attempts`. Both text and JSON omit CAPTCHA guesses and raw portal responses.

### Choose a named profile

If you already have a [ChatEnv](chatenv.md) profile called `campus`, log in and check the name returned by the portal.

```bash
ecnu home login -e campus -I
ecnu home info --env campus
```

`home login`, `info`, `status`, `user`, and `logout` all accept `-e`, `--env`, or `--profile`. You can also use `ecnu -e campus home login`. Conflicting profile names at the root and subcommand levels cause an error. Each selection applies to one command.

### Check whether a session works

- `ecnu home status -e campus --json` shows local metadata with cookies and CSRF values redacted. A saved session can expire.
- `ecnu home info -e campus` and `ecnu home user -e campus` contact the portal. Both can use a valid session in `tokens/ECNU/campus.json` even when `campus.env` is absent. They never create or update the session file.
- If the session is missing or the portal redirects to its login page, follow the prompt and log in with the same profile. Login requires write access and reports storage errors.
- `ecnu net check` checks campus network access. It cannot verify a portal session or a saved password.

### Verification codes

Install `ChatECNU[captcha]` for automatic CAPTCHA recognition. Use `--sms-code` if the portal requests SMS verification. The hidden `home login-init` and `home login --captcha` commands still support manual CAPTCHA entry. See [ChatEnv Variables](chatenv.md) for automatic refresh.

## Campus network access {#network-login}

ChatECNU connects directly to the SRun API using a native Python client. It reads `ECNU_USERNAME` and `ECNU_PASSWORD` from ChatEnv. To customize the authentication endpoint or access controller ID, set `ECNU_NETWORK_BASE_URL` and `ECNU_NETWORK_AC_ID` in the same profile.

Use `chatenv new -t ecnu -i` to create a named profile such as `campus`. All network commands accept `-e` or `--env` before `net`. You can also place `-e`, `--env`, or `--profile` after `net login` and `net autologin`. Conflicting profile names cause an error.

| Command | Behavior |
| --- | --- |
| `ecnu -e campus net check --json` | Checks the current network session without a password |
| `ecnu net login -e campus -I` | Logs in and checks that the network is online |
| `ecnu net autologin --env campus -I` | Checks first and logs in only if the network reports an offline session |
| `ecnu -e campus net logout -I` | Logs out and verifies the offline state |

For a single check, `ecnu net autologin --json -I` returns `autologin` in the `action` field. If the network session is already online, the command skips login and returns `skipped=true`. A skipped login leaves the selected profile’s password unverified. Use `net check` if you only need status.

## Visitor accounts {#visitor}

```bash
ecnu visitor list
ecnu visitor get --id 10256703
ecnu visitor create --remark GuestA --dry-run -I
ecnu visitor default -I
```

Mutation commands support `--dry-run`.

## Scheduled automatic login on macOS

`chatecnu net autologin` and `ecnu net autologin` both check once and skip login if you are already online. For scheduled checks, use `--install-service` to install a LaunchAgent for the current user.

```bash
# Preview without writing files or starting a job
ecnu net autologin --install-service --interval 60 --dry-run --json
# Install and start the current user's LaunchAgent
ecnu net autologin --install-service --interval 60
# Inspect the service and latest check
ecnu net autologin --service-status --json
# Stop and remove the job, retaining ChatEnv configuration
ecnu net autologin --uninstall-service
```

The service follows the current macOS system route. Whichever interface macOS selects is used for checks, login, and recovery; the CLI does not store or select an interface. `--probe-url` defaults to `https://www.baidu.com/` and uses HTTPS reachability rather than ICMP ping.

It runs every `--interval` seconds (default 60) by invoking the installed package through `python -m chatecnu net autologin`. Login requires two consecutive failed probes and an explicit offline portal response. Unknown status, an authenticated network outage, and missing ChatEnv credentials do not cause blind logins. Attempts have a five-minute cooldown and a lock prevents concurrent checks.

Configure ECNU with `chatenv` before installing the service. Each check reloads `ECNU_USERNAME` and `ECNU_PASSWORD` from the selected ChatEnv profile. If you omit `-e`, the service uses the active profile. The service stores neither the account nor the password.

Configuration and state live in `$CHATARCH_HOME/chatecnu/wifi-autologin/` and the job in `~/Library/LaunchAgents/com.chatarch.ecnu.wifi-autologin.plist`. Reinstallation backs up old configuration and removes stale account snapshots. This is a per-user Mac service, inactive during shutdown, sleep, or user logout.
