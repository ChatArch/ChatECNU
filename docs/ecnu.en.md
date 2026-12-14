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

### Explicit campus-network setup

`pip install` does not modify user files. The default Python backend needs no auth_client installation. The following explicit offline installer prepares only the Linux x86_64 binary compatibility backend:

```bash
ecnu net install --dry-run --json
ecnu net install --json
# Update only this ChatEnv profile without activating it:
ecnu net install --profile campus --json
# Customize a new endpoint configuration; never pass credentials or tokens:
ecnu net install --host login.ecnu.edu.cn --ac-id 1 --campus-url "" --campus-postfix ""
```

Managed files default to `$CHATARCH_HOME/chatecnu/` (`~/.chatarch/chatecnu/` when unset): `bin/auth_client` and `config/auth-setting.toml`. The legacy entries `~/.local/bin/auth_client` and `~/.auth-setting` are thin symlinks. Usable existing legacy files are preserved byte-for-byte and selected as-is, never relocated; repeated installation does not rewrite files. Endpoint options affect newly generated settings only; replacing existing settings requires explicit `--force`. Replaced files/symlinks are backed up under `chatecnu/backups/<id>/`; unknown symlink targets stay untouched, and directory conflicts always fail.

`--dry-run` creates no directories or ChatEnv profiles. `--json` reads back paths, sources and actions, not profile values. Only `ECNU_AUTH_CLIENT` / `ECNU_AUTH_SETTING_FILE` are updated through EnvStore; credentials and other values are preserved. No login, restart, daemon installation or download occurs. Mac, Windows and Linux ARM fail before writes, including dry-run.

## Campus network access {#network-login}

`ECNU_NETWORK_BACKEND=python` is the default: SRun HTTP runs directly, without `auth_client` or password-bearing child-process argv. It reuses ChatEnv `ECNU_USERNAME` / `ECNU_PASSWORD` and native `ECNU_NETWORK_BASE_URL` / `ECNU_NETWORK_AC_ID`; Python imports legacy settings only with explicit `--setting-file`; login/logout verify the resulting online state and JSON reports `backend=python`. Only explicit `ECNU_NETWORK_BACKEND=binary` uses the legacy binary, where login still requires `--allow-argv-password`; `--auth-client` / `ECNU_AUTH_CLIENT` apply only to binary. The default Python path does not require `net install`.

Use `-e`, `--env`, or `--profile` after `net login`, `net autologin`, or `net install` to select a ChatEnv profile. All network commands still accept `-e` or `--env` before `net`. For `net check` and `net logout`, use only that root position. Conflicting profile names cause an error.

```bash
ecnu -e campus net check --json
ecnu net login -e campus -I
ecnu net autologin --env campus -I
# To log out, run this command separately
# ecnu -e campus net logout -I
```

For a single check, `ecnu net autologin --json -I` returns `autologin` in the `action` field. If the network session is already online, `skipped` is `true`.

New settings contain only these four TOML fields, with no credentials:

```toml
host = "login.ecnu.edu.cn"
acid = 1
campus_url = ""
campus_postfix = ""
```

After installation, the wrapper reads the installer-configured `ECNU_AUTH_SETTING_FILE` and passes `-c` to the helper. `--host` accepts a hostname or IPv4 with an optional port, not a scheme/path/userinfo; `--ac-id` is a positive integer. Usable existing settings must be valid TOML containing all four fields. Preview backups/replacements with `--force --dry-run --json`, then remove `--dry-run` after review. Backups are not automatically restored. OS-level I/O failures can leave partial files; inspect paths/actions and retry safely.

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
