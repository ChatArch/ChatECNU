# Network recovery through the existing CLI

- `ecnu net autologin --install-service --interval 60` installs a per-user macOS LaunchAgent invoking `python -m chatecnu net autologin --service-run`.
- Both CLI entrypoints advertise only `net autologin` in help and command trees. Existing jobs and scripts using `net ensure-login` still work. One-shot JSON results keep the invoked command name in `action`.
- `--dry-run` performs read-only validation; it creates no files or jobs.
- `--service-status` reports the latest safe state and current system-selected interface; `--uninstall-service` removes only the owned job.
- The service follows the macOS routing table and does not accept an interface selector.
- Each run reloads `ECNU_USERNAME` and `ECNU_PASSWORD` from the selected ChatEnv ECNU profile. No account snapshot, password file, separate credential fallback, or explicit credential option is used.
- Two failed HTTPS probes plus an explicit offline portal result trigger a login. Unknown status and missing ChatEnv values do not.
- Failed attempts have a five-minute cooldown and concurrent ticks do not overlap.

## Profile selection

- Accept `-e campus`, `--env campus` or `--profile campus` after `net login`, `net autologin` or `net install`. The selected file supplies credentials and settings without reading the active file.
- A username-only profile must prompt for its own password or fail under `-I`. A conflicting root selection must fail before any request, file update or service action.
- `net autologin --install-service` passes the selection to the scheduled command. `net check` and `net logout` still use only the root selector.
