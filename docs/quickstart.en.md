# Quickstart

## Install

ChatECNU requires Python 3.10 or later. Activate the target virtual environment, then use the same interpreter to install or upgrade the package and check its location.

```bash
python --version
python -m pip install --upgrade ChatECNU
python -m pip show ChatECNU
```

Install CAPTCHA OCR support when needed:

```bash
python -m pip install --upgrade "ChatECNU[captcha]"
```

## Prepare ChatEnv

List existing profiles with `chatenv list -t ecnu`. The portal and campus network share `ECNU_USERNAME` and `ECNU_PASSWORD`.

- Run `chatenv init -t ecnu -i` to configure the active account. If the values are already available, `chatenv init -t ecnu -I` disables prompting.
- To create a separate profile, run `chatenv new -t ecnu -i`. Enter a name such as `campus` and review each field. The active profile stays unchanged.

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

## Check campus network access

The native Python client is ready after installing ChatECNU. Run `ecnu net check --json` to check the network without a password. Run `ecnu net autologin -I` to check once and log in with the active profile only if the network reports that you are offline.

For a named profile, specify the name on each command.

```bash
ecnu -e campus net check --json
ecnu net autologin -e campus -I
```

To log in directly, use `ecnu net login -e campus -I`. Set `ECNU_NETWORK_BASE_URL` and `ECNU_NETWORK_AC_ID` to customize the authentication endpoint and access controller ID. See [campus network access](ecnu.md#network-login).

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
