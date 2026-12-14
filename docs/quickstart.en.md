# Quickstart

## Install

```bash
pip install ChatECNU
```

Install CAPTCHA OCR support when needed:

```bash
pip install "ChatECNU[captcha]"
```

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

## Prepare ChatEnv

ChatECNU registers the ChatEnv type `ecnu`. To enter credentials interactively, run `chatenv init -t ecnu -i`. The `-I` option below disables prompting.

```bash
chatenv list
chatenv init -t ecnu -I
```

Common variables:

```text
ECNU_USERNAME=your account
ECNU_PASSWORD=your password
```

See [ChatEnv Variables](chatenv.md) for the full schema.

## CLI Smoke

```bash
ecnu --version
ecnu --tree
ecnu --tree-brief
```

## Verify portal access

ChatEnv uses `~/.chatarch/envs/ECNU/.env` by default. After login, check the name returned by `home info`.

```bash
ecnu home login -i
ecnu home info
```

For an existing named profile such as `campus`, use these two commands instead. The active profile stays unchanged.

```bash
ecnu home login -e campus
ecnu home info -e campus
```

`ecnu home status -e campus` only reports local session metadata. See [portal session checks](ecnu.md#portal).

## Campus Network Smoke

```bash
ecnu net check --json
ecnu net autologin -I
```

For the named profile `campus`, run `ecnu net autologin -e campus -I` to log in if needed. To check connectivity alone, run `ecnu -e campus net check --json`.

`ECNU_NETWORK_BACKEND=python` is the default: SRun HTTP runs directly, without `auth_client` or password-bearing child-process argv. It reuses ChatEnv `ECNU_USERNAME` / `ECNU_PASSWORD` and native `ECNU_NETWORK_BASE_URL` / `ECNU_NETWORK_AC_ID`; Python imports legacy settings only with explicit `--setting-file`; login/logout verify the resulting online state and JSON reports `backend=python`. Only explicit `ECNU_NETWORK_BACKEND=binary` uses the legacy binary, where login still requires `--allow-argv-password`; `--auth-client` / `ECNU_AUTH_CLIENT` apply only to binary. The default Python path does not require `net install`.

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
