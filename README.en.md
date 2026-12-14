# ChatECNU

ChatECNU is a tool package for ECNU portal access and campus-network access. The package name remains `ChatECNU`; the daily command is `ecnu`.
The installed `chatecnu` command remains a compatibility alias. Both entry points share the same Click object, whose tree uses the canonical `ecnu` root.

## Documentation

| Task | Link |
| --- | --- |
| Installation and smoke checks | https://arch.gh.wzhecnu.cn/ChatECNU/en/quickstart/ |
| CLI tree | https://arch.gh.wzhecnu.cn/ChatECNU/en/cli-tree/ |
| ChatEnv variables | https://arch.gh.wzhecnu.cn/ChatECNU/en/chatenv/ |
| ECNU usage | https://arch.gh.wzhecnu.cn/ChatECNU/en/ecnu/ |

## Install

```bash
pip install ChatECNU
```

For CAPTCHA OCR support:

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

## Command Shape

The current command surface can be read back from the Click registry with `ecnu --tree`, which includes parameter signatures by default. `ecnu --tree-brief` keeps command nodes and descriptions while omitting parameter signatures:

```text
ecnu
├── --help  # Show this message and exit.
├── --version  # Show the version and exit.
├── --tree  # Print the registered CLI tree and exit.
├── --tree-brief  # Print the registered CLI tree without parameter signatures and exit.
├── --env ENV-PROFILE  # ChatEnv 配置名。
├── home  # ECNU 门户。
│   ├── info [--env ENV-PROFILE] [--json]  # 门户首页摘要。
│   ├── login [--env ENV-PROFILE] [--username USERNAME] [--password PASSWORD] [--sms-code SMS-CODE] [--json] [--interactive]  # 登录门户。
│   ├── logout [--env ENV-PROFILE] [--json]  # 退出门户会话。
│   ├── status [--env ENV-PROFILE] [--json]  # 门户会话状态。
│   └── user [--env ENV-PROFILE] [--json]  # 门户用户信息。
├── net  # 校园网联网。
│   ├── autologin [--env ENV-PROFILE] [--install-service] [--uninstall-service] [--service-status] [--interval INTERVAL] [--probe-url PROBE-URL] [--dry-run] [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--username USERNAME] [--password PASSWORD] [--allow-argv-password] [--json] [--interactive]  # 离线时登录。
│   ├── check [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--json]  # 检查在线状态。
│   ├── install [--env ENV-PROFILE] [--host HOST] [--ac-id AC-ID] [--campus-url CAMPUS-URL] [--campus-postfix CAMPUS-POSTFIX] [--force] [--dry-run] [--json]  # 离线准备联网工具与设置，不登录。
│   ├── login [--env ENV-PROFILE] [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--username USERNAME] [--password PASSWORD] [--allow-argv-password] [--json] [--interactive]  # 登录。
│   └── logout [--auth-client AUTH-CLIENT-PATH] [--setting-file SETTING-FILE] [--username USERNAME] [--json] [--interactive]  # 退出校园网。
└── visitor  # 访客账号。
    ├── create [--remark REMARK] [--dry-run] [--json] [--interactive]  # 创建访客账号。
    ├── default [--password1 PASSWORD1] [--password2 PASSWORD2] [--remark REMARK] [--json] [--interactive]  # 维护默认访客账号。
    ├── delete [--id VISITOR-ID] [--dry-run] [--json] [--interactive]  # 删除访客账号。
    ├── get [--id VISITOR-ID] [--account ACCOUNT] [--json]  # 查询访客账号。
    ├── list [--json]  # 列出访客账号。
    └── update [--id VISITOR-ID] [--remark REMARK] [--password PASSWORD] [--dry-run] [--json] [--interactive]  # 更新访客备注和密码。
```

### Portal login and queries

By default, ChatEnv reads `~/.chatarch/envs/ECNU/.env`. Once your account is configured, run `ecnu home login` and check the name returned by `ecnu home info`.

To use an existing named profile such as `campus`, select it on each command. The active profile stays unchanged.

```bash
ecnu home login -e campus
ecnu home info -e campus
ecnu home status --env campus
ecnu home user --profile campus
ecnu home logout -e campus
```

`chatecnu -e campus home login` and `chatecnu home login -e campus` are equivalent. A named profile never fills missing credentials from the active profile or the process environment.

`home status` only shows local session metadata. Use `home info` or `home user` to verify the session with the portal. Both queries leave `~/.chatarch/tokens/ECNU/<profile>.json` untouched. For a missing or expired session, log in again with the same profile. Login requires write access to the session file.

### Campus network access

Use `-e`, `--env`, or `--profile` after `net login`, `net autologin`, or `net install` to select a ChatEnv profile. All network commands still accept `-e` or `--env` before `net`. For `net check` and `net logout`, use only that root position. Conflicting profile names cause an error.

```bash
ecnu -e campus net check --json
ecnu net login -e campus -I
ecnu net autologin --env campus -I
# To log out, run this command separately
# ecnu -e campus net logout -I
```

`ECNU_NETWORK_BACKEND=python` is the default: SRun HTTP runs directly, without `auth_client` or password-bearing child-process argv. It reuses ChatEnv `ECNU_USERNAME` / `ECNU_PASSWORD` and native `ECNU_NETWORK_BASE_URL` / `ECNU_NETWORK_AC_ID`; Python imports legacy settings only with explicit `--setting-file`; login/logout verify the resulting online state and JSON reports `backend=python`. Only explicit `ECNU_NETWORK_BACKEND=binary` uses the legacy binary, where login still requires `--allow-argv-password`; `--auth-client` / `ECNU_AUTH_CLIENT` apply only to binary. The default Python path does not require `net install`.

Do not print or commit passwords, cookies, SMS codes, or session values.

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
