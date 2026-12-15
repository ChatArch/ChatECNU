# Changelog

## 0.3.0 - 2026-12-15

- Verify the built wheel and both CLI entry points in a clean Python 3.10 environment in CI. Document the minimum Python version and upgrade command.
- Use the native Python SRun client for all campus network operations. Remove the bundled executable, `net install`, its Python installer API, the binary client, and TOML settings support.
- Drop `--auth-client`, `--setting-file`, `--allow-argv-password`, `ECNU_NETWORK_BACKEND`, `ECNU_AUTH_CLIENT`, and `ECNU_AUTH_SETTING_FILE`. Use ChatEnv for credentials and configure custom endpoints with `ECNU_NETWORK_BASE_URL` and `ECNU_NETWORK_AC_ID`.
- Accept `-e`, `--env`, and `--profile` after `net login` and `net autologin`. Reject conflicting profile selections. For `net check` and `net logout`, keep using `-e` or `--env` before `net`.
- Rename `net ensure-login` to `net autologin` for both `ecnu` and `chatecnu`. The new command reports `autologin` as its JSON action. New LaunchAgents use the new name. Existing scripts and LaunchAgents can still use the hidden `ensure-login` alias.
- Accept `-e`, `--env`, and `--profile` on `home login`, `info`, `status`, `user`, and `logout`. Keep root-level `-e` and reject conflicting selections.
- Require `chatenv>=0.2.15,<0.3.0` for isolated named profiles. Missing credentials no longer fall back to the active profile or process environment.
- Read portal sessions through ChatEnv without rewriting tokens on page requests. A valid named session works even without its env file. Missing or expired sessions prompt a login for the selected profile, and explicit login still reports storage failures.
- Remove CAPTCHA guesses from login output. `home login --json` now returns an outcome summary and attempt counts without raw portal responses.

## 0.2.11 - 2026-11-27

- Make automatic network recovery ChatEnv-only: reload `ECNU_USERNAME` and `ECNU_PASSWORD` from the selected ECNU profile on every run, with no account snapshot, Keychain fallback, or password prompt.
- Make service installation and recovery follow the macOS system route; remove the CLI interface selector so the system-selected network is always used.
- Migrate stale service configuration by dropping stored account and credential fields, and report the active system interface and ChatEnv profile in service status.
- Add regression coverage and synchronize bilingual documentation with the ChatEnv-only, system-routed service model.


## 0.2.10 - 2026-11-26

- Add macOS `--interface` to existing network commands with bound DNS/HTTP, verified TLS, and no global resolver or route changes.
- Extend `net ensure-login` with user-service installation, status, removal, interval/probe options, write-free previews and private Keychain setup. No extra CLI entrypoint.
- Recovery runs through the package, confirms repeated probe failures and offline authentication, limits retries, locks concurrent checks and skips other routers.
- Reuse matching ChatEnv credentials or Keychain; preserve credentials on removal and back up/restore jobs during migration.
- Add recovery, transport, lifecycle and CLI regression coverage, with synchronized bilingual docs.

## 0.2.9 - 2026-10-15

- 校园网默认改为纯 Python HTTP 后端，直接实现 check/login/logout/ensure-login；不运行 auth_client，不需要密码 argv opt-in。
- 默认Python无需auth_client或.auth-setting；原生端点通过ECNU_NETWORK_BASE_URL/ECNU_NETWORK_AC_ID读取，旧设置格式仅显式导入。
- 增加 ECNU_NETWORK_BACKEND=python|binary；旧二进制仅显式选择，保留原有 argv 安全门禁。复用现有 ChatEnv 凭据与设置文件。
- 原程序差分验证的普通 MD5、XEncode、自定义 Base64 与 SHA1；认证后重新检查在线状态，同主机 HTTPS 升级保持参数不变，拒绝跨主机跳转并屏蔽敏感请求/响应。

## 0.2.8

### Fixed

- Require `chatenv>=0.2.13,<0.3.0` so normal installs receive full default masking of ECNU password fields, including existing-value hints in `chatenv init`.
- Verify all ECNU password fields use the shared sensitive-field masking behavior. Existing network login/logout semantics and the explicit legacy argv-password safety gate remain unchanged.

## 0.2.7

### Added

- `ecnu net install` / `chatecnu net install` and importable `install_network_auth()` / `state_paths()` APIs for explicit offline Linux x86_64 helper/config setup (no pip post-install hooks, login, daemon or network download).
- Managed ChatArch service paths with safe legacy symlinks, byte-preserving reuse, backed-up explicit `--force`, truly write-free `--dry-run`, endpoint options, and path/action JSON readback.
- EnvStore-only updates of the two network path keys, credential preservation and named-profile isolation; Python 3.10 uses a bounded conditional `tomli` dependency.
- Installer filesystem/platform/profile/CLI/docs regression tests; bilingual setup and API docs aligned with the registered command tree.
- Require ChatNet 0.2.4+ so its ChatStyle dependency is compatible with the shared 0.2 runtime and normal pip resolution.

### Fixed

- Require a real tag reference for manual publishing and enforce tag/version/default-branch checks for every publish trigger.

## 0.2.6

### Changed

- Migrate the top-level Click tree to `chatstyle.add_tree_option()`: `ecnu --tree` includes parameter signatures, while `ecnu --tree-brief` keeps nodes and descriptions without signatures.
- Raise the shared runtime bounds to `chatstyle>=0.2.0,<0.3.0` and `chatenv>=0.2.10,<0.3.0`.
- Keep `chatecnu` as a compatibility alias while using canonical `ecnu` as the tree root, with matching docs, package tests, and installed CLI smoke coverage.

## 0.2.5

### Changed

- Broaden the docs extra to the current ChatArch `mkdocs-material>=9.5,<10.0` window while preserving the existing Material icon renderer.
- Harden package publishing with a default-branch ancestry guard and an explicitly named OIDC PyPI publish step.
- Expand CI to Python 3.10/3.11/3.12 and add installed `ecnu --version` / `ecnu --tree` smoke checks.
- Point package homepage metadata at the ChatArch docs domain.
- This release only changes packaging, docs, and workflow guardrails; it does not change ECNU portal, campus-network, token-store, visitor-account, or `auth_client` runtime behavior.

## 0.2.4

### Changed

- 门户 Web/API 会话从 ChatEnv stable profile 中迁出，默认保存到 ChatEnv runtime token-store：`~/.chatarch/tokens/ECNU/<profile>.json`。
- 将 ChatEnv 依赖下界提高到 `chatenv>=0.2.7,<0.3.0`，并注册 `chatenv.token_refreshers` provider：`chatenv token refresh ECNU <profile>` 使用同名 stable env profile 发起非交互 OCR 自动登录，由 ChatEnv 写 runtime token-store；短信验证码或验证码候选失败时 fail closed。
- `ECNU_COOKIE` 不再作为 `ecnu` ChatEnv 类型的稳定变量；账号、密码、Base URL 和本机 `auth_client` 配置仍保留在 `envs/ECNU/<profile>.env`。
- `ecnu home status --json` 现在返回 token-store 路径、profile、token 类型和脱敏会话摘要；原始 Cookie 值不会输出。
- 隐藏的 `home cookie-header` raw Cookie 输出已禁用。

## 0.2.3

### Fixed

- 修复 MkDocs 首页 Material 图标没有渲染、裸露 `:material-*:` 文本的问题。
- 新增文档渲染回归测试，要求中英文首页生成 HTML 中不再出现 literal `:material-` token。

## 0.2.2

### Added

- 新增顶层 `ecnu --tree`，从当前 Click 注册命令面生成可回读命令树。

### Changed

- README、quickstart、命令树、接口树与 `ecnu --tree` 输出同步；隐藏诊断命令不进入主用户树。
- 将 ChatEnv 依赖下界提高到已发布的 `chatenv>=0.2.4,<0.3.0`。

## 0.2.1

### Fixed

- 内置 Linux x86_64 `auth_client` 到 PyPI wheel/sdist，默认 `ecnu net ...` 不再依赖内网下载或机器预装 PATH。
- `ecnu net check` 现在解析 `auth_client check` 的 stdout/stderr，JSON 和 human 输出都会显示 `online`、`account`、`username`。
- `ecnu net logout` 未提供用户名时会先执行 `auth_client check` 并从 `Username=...` 提取当前登录账号，再执行退出，和 `/nas/resources/ecnu_login.sh` 的 `mylogout` 逻辑一致。

## 0.2.0

### Changed

- 命令面重整为三组：`ecnu home ...`、`ecnu net ...`、`ecnu visitor ...`。
- 门户相关动作从顶层移入 `home`：`home login/info/status/user/logout`。
- 校园网联网只保留 `net`：`net check/login/logout/ensure-login`；不再注册 `auth` 或 `network-auth`。
- ChatEnv 对外类型收敛为 `ecnu`；门户和校园网共用 `ECNU_USERNAME` / `ECNU_PASSWORD`。
- 文档和命令树同步改为新结构。

## 0.1.1

### Added

- 新增 `chatecnu.network_auth`，提供 API 优先的 ECNU 校园网 `auth_client` 包装。
- 新增校园网检查、登录、退出和离线再登录能力；`check` 不需要凭据，`logout` 只需要用户名，登录默认拒绝执行，只有显式 `--allow-argv-password` 才使用旧的 `auth_client -p PASSWORD` 路径。
- 外部 `auth_client` 即使退出码为 0，只要输出缺设置文件等错误日志，也会转成结构化失败。
- 新增 ChatEnv 字段 `ECNU_AUTH_CLIENT` 和 `ECNU_AUTH_SETTING_FILE`；门户和校园网共用 `ECNU_USERNAME` / `ECNU_PASSWORD`。

## 0.1.0

- Initial package release.
