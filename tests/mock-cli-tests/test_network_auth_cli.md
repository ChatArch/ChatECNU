# Campus network commands

Run Click against an isolated ChatEnv directory. Simulate network calls on the Python client and reject unexpected HTTP requests.

- Check online status without a password. Confirm the JSON action, Python backend, account and online state.
- Log in with explicit test inputs or a selected profile. Verify the endpoint and AC ID come from the same profile. Ignore obsolete settings.
- Exercise both `net autologin` and its hidden alias `net ensure-login`. Skip login when online, log in when offline and stop on an unknown status. Keep the invoked name in the JSON action.
- Log out by username or resolve the current online account when no username is configured.
- Check that failed authentication exits nonzero. Keep passwords out of human output and every JSON field, including diagnostics.
- Reject the removed `net install` command and the options `--auth-client`, `--setting-file` and `--allow-argv-password`. Keep `--install-service` available on `net autologin`.
