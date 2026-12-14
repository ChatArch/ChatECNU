# CLI Tree

This page lists only visible implemented commands. Hidden diagnostics are not part of the main user tree. See [Capability Map](capability-map.md) for boundaries and [Interface Tree](interface-tree.md) for Python mappings.

## Current Visible Command Tree

The following tree comes from the current Click registry and can be read back with `ecnu --tree`, which includes parameter signatures by default. `ecnu --tree-brief` keeps command nodes and descriptions while omitting parameter signatures:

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

The `chatecnu` command remains a compatibility alias and shares the same entry point as `ecnu`; both trees use the canonical `ecnu` root.

Hidden `debug`, `selftest`, `home login-init/login-auto/session-info`, and `visitor lock` entries remain available for diagnostics/internal flows, but are not part of the main user tree. `home cookie-header` is disabled to avoid raw cookie leaks.

## home {#home}

`ecnu home login -e campus` and `ecnu -e campus home login` are equivalent. Each visible `home` subcommand accepts `-e`, `--env`, and `--profile`. Omit the option to use ChatEnv’s `ECNU/.env`.

## net {#net}

See the `net` subtree in the `ecnu --tree` output above.

## visitor {#visitor}

See the `visitor` subtree in the `ecnu --tree` output above.

## Update Rules

- Update this page and the `ecnu --tree` tests whenever a visible command changes.
- Do not list planned commands as implemented commands.
- Do not put old command names in the main tree.
