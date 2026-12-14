# 命令树

这页只列当前已实现的可见命令。隐藏诊断命令不放进主树。能力边界见 [能力地图](capability-map.md)，Python 映射见 [接口树](interface-tree.md)。

## 当前可见命令树

以下内容来自 `ecnu --tree` 的当前 Click 注册表输出，默认包含参数签名；`ecnu --tree-brief` 保留命令节点和说明，但省略参数签名：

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

`chatecnu` 命令作为兼容别名保留，与 `ecnu` 共享同一入口；两个入口的命令树都固定以规范名 `ecnu` 为根。

隐藏的 `debug`、`selftest`、`home login-init/login-auto/session-info` 和 `visitor lock` 仍保留给诊断/内部流程，不作为主用户树展示；`home cookie-header` 为避免 raw Cookie 泄漏已禁用。

## home {#home}

`ecnu home login -e campus` 与 `ecnu -e campus home login` 等效。每个可见的 `home` 子命令都支持 `-e`、`--env` 和 `--profile`。不指定时读取 ChatEnv 的 `ECNU/.env`。

## net {#net}

见上方 `ecnu --tree` 中的 `net` 子树。

## visitor {#visitor}

见上方 `ecnu --tree` 中的 `visitor` 子树。

## 更新规则

- 新增可见命令时，同步更新本页和 `ecnu --tree` 测试。
- 计划中但未实现的能力不要写入命令树。
- 本页只列当前可用入口。
