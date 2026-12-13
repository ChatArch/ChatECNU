# test_ecnu_cli

## Case 1: mock client should cover the full ECNU command chain

### Setup

- Patch `chatecnu.ecnu.cli.make_client` with an in-memory fake client.
- Set `CHATARCH_HOME` to a temporary directory.
- Do not perform network requests.

### Expected Behavior

- `ecnu home login-init` calls `login_init`.
- `ecnu home login --captcha ...` supports the hidden manual captcha path and calls `login`.
- `ecnu home login` without `--captcha` resolves credentials and calls `login_auto`.
- `ecnu home status` defaults to a human summary and `--json` returns the redacted JSON payload.
- Advanced helpers such as `home login-init` and `selftest` still work when called directly but are hidden from the default help surface; raw `home cookie-header` output is disabled.
- `ecnu home info`, `ecnu home user`, hidden `debug auth-log`, hidden `debug detail-log`, and visitor commands call their matching client methods.
- Visitor mutation commands support `--dry-run`.
- Visitor mutations default to readable summaries unless `--json` is requested.

## Case 2: visitor default should provision deterministic default visitor accounts

### Setup

- Set `ECNU_USERNAME`, `ECNU_VISITOR_PASSWORD1`, `ECNU_VISITOR_PASSWORD2`, and `ECNU_VISITOR_REMARK`.
- Patch `make_client` with an in-memory fake client that initially has only `mock-userm1`.

### Expected Behavior

- Running `ecnu visitor default -I` updates `mock-userm1`.
- The command creates `mock-userm2` if it does not exist, then updates its password.
- The command prints a short human summary by default.

## Case 3: default help should hide advanced or sensitive commands

### Setup

- Render Click help for `ecnu`, `ecnu home`, and `ecnu visitor`.

### Expected Behavior

- The top-level help shows only `home`, `net`, and `visitor`.
- Portal commands are visible under `ecnu home`.
- Advanced or sensitive commands/options such as `cookie-header`, `login-init`, `login-auto`, `selftest`, `auth-log`, `detail-log`, `debug`, `visitor lock`, `--cookie`, and `--state-file` are hidden from the top-level help surface.

## Case 4: explicit env file should provide login defaults

### Setup

- Create a temporary env file with `ECNU_USERNAME`, `ECNU_PASSWORD`, and `ECNU_BASE_URL`.
- Patch `make_client` with an in-memory fake client.

### Expected Behavior

- Running `ecnu --env-file <file> home login --rounds 1 --topk 1 -I` succeeds without passing `--username` or `--password`.
- The fake client receives credentials loaded from the env file and routes them through auto-login.

## Case 5: reading the portal on a read-only ChatEnv token store

- Run the real client against a fake HTTP transport with writes to ChatEnv denied.
- A missing, malformed or expired session gives a portal login hint for the selected profile. No token is created or overwritten.
- A valid session supplies its cookies to the request. Changes to response cookies stay in memory during a page lookup.
- Explicit session changes still surface storage failures. An explicit legacy state file stays independent of ChatEnv.

## Case 6: an incomplete named ECNU profile stays isolated

- Provide active and process credentials. Select a named profile containing only a username, or a session with no matching env file.
- Both portal and network login must require the missing password. A read-only lookup may still use the named token.

## Case 7: select the same ChatEnv profile before or after a portal command

- Configure distinct fake credentials and portal URLs in the active `ECNU/.env` and named `ECNU/campus.env` files.
- With no profile option, `ecnu home login -I` uses the active configuration and the default session.
- `ecnu -e campus home login -I` and `chatecnu home login -e campus -I` select the same credentials, URL, and named session. The active file and default session stay unchanged.
- `home login`, `info`, `status`, `user`, and `logout` accept `-e`, `--env`, or `--profile` after the command. Local status reports the selected session even when the token is absent.
- Conflicting root and command profile names produce a usage error before any network request or session write.

## Case 8: portal login reports only the outcome

- Return a fake login result containing CAPTCHA candidates, attempt details, and raw server data. Cover success, a request for SMS verification, and failure.
- Neither the human-readable result nor `home login --json` includes CAPTCHA text, raw responses, or credentials.
- The JSON summary reports `success` and `requires_sms`. For automatic attempts it also reports `aborted`, `rounds`, and `captcha_attempts`.

## Case 9: profile and token boundaries

- Do not send a saved session to a changed portal URL or reuse it after a profile changes accounts. A read-only request must leave the old record intact.
- Filtered log lookups use a read-only POST. A login redirect or HTTP 401 gives the same login hint as a missing session.
- Named profiles retain literal values through network tool installation and token refresh. No process variables are substituted.
- A separate `default.env` cannot take over the active token. The optional `.env` suffix on a profile name selects the same token.
