# CLI tests

Verify the installed command tree with `ecnu --tree` and `chatecnu --tree`. Both entry points use the `ecnu` root. The visible network commands are `autologin`, `check`, `login`, and `logout`.

The offline tests in [test_cli.py](../test_cli.py) exercise the registered Click tree. [Mock CLI tests](../mock-cli-tests/) cover authentication with synthetic profiles and simulated responses.
