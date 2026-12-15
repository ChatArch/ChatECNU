from click.testing import CliRunner

from chatecnu.config import ECNUConfig
from chatecnu.cli import main
from chatecnu.ecnu.cli import format_network_auth_result, load_chatenv, redact_state
from chatecnu.network_auth import NetworkAuthResult


def test_help_lists_ecnu_commands():
    result = CliRunner().invoke(main, ["--help"])

    assert result.exit_code == 0
    assert "--tree" in result.output
    assert "--tree-brief" in result.output
    assert "home" in result.output
    assert "net" in result.output
    assert "visitor" in result.output
    assert "status" not in result.output


def test_tree_option_renders_visible_registered_command_surface():
    result = CliRunner().invoke(main, ["--tree"])

    assert result.exit_code == 0
    assert result.output.startswith("ecnu\n")
    assert "--tree" in result.output
    assert "--tree-brief" in result.output
    assert "--version" in result.output
    assert "--env ENV-PROFILE" in result.output
    assert "├── home" in result.output
    assert "│   ├── info" in result.output
    assert "│   ├── login [--env ENV-PROFILE] [--username USERNAME]" in result.output
    assert "│   ├── logout" in result.output
    assert "│   ├── status" in result.output
    assert "│   └── user" in result.output
    assert "├── net" in result.output
    net = result.output.split("├── net", 1)[1].split("└── visitor", 1)[0]
    assert "│   ├── check [--json]" in net
    assert "│   ├── autologin [--env ENV-PROFILE] [--install-service]" in net
    assert "│   ├── login [--env ENV-PROFILE] [--username USERNAME]" in net
    assert "│   └── logout [--username USERNAME]" in net
    for removed in ("── install ", "--auth-client", "--setting-file", "--allow-argv-password"):
        assert removed not in net
    assert "ensure-login" not in result.output
    assert "└── visitor" in result.output
    assert "    ├── create" in result.output
    assert "    ├── default" in result.output
    assert "    ├── delete" in result.output
    assert "    ├── get" in result.output
    assert "    ├── list" in result.output
    assert "    └── update" in result.output
    assert "debug" not in result.output
    assert "selftest" not in result.output
    assert "lock" not in result.output
    assert "hello" not in result.output


def test_tree_brief_omits_parameter_signatures_but_keeps_nodes_and_descriptions():
    result = CliRunner().invoke(main, ["--tree-brief"])

    assert result.exit_code == 0
    assert result.output.startswith("ecnu\n")
    assert "├── --env  # ChatEnv 配置名。" in result.output
    assert "│   ├── login  # 登录门户。" in result.output
    assert "│   ├── autologin  # 离线时登录。" in result.output
    assert "ensure-login" not in result.output
    assert "    └── update  # 更新访客备注和密码。" in result.output
    assert "[--username USERNAME]" not in result.output
    assert "ENV-PROFILE" not in result.output
    assert "── install " not in result.output


def test_tree_uses_canonical_root_through_chatecnu_compatibility_alias():
    result = CliRunner().invoke(main, ["--tree-brief"], prog_name="chatecnu")

    assert result.exit_code == 0
    assert result.output.startswith("ecnu\n")


def test_selftest_runs_without_network():
    result = CliRunner().invoke(main, ["selftest"])

    assert result.exit_code == 0
    assert '"ok": true' in result.output


def test_ecnu_config_loads_from_chatarch_envs(tmp_path, monkeypatch):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    env_file = tmp_path / "chatarch" / "envs" / "ECNU" / ".env"
    env_file.parent.mkdir(parents=True)
    env_file.write_text(
        "ECNU_USERNAME='from-chatarch'\nECNU_PASSWORD='secret'\nECNU_BASE_URL='https://example.invalid'\n",
        encoding="utf-8",
    )

    load_chatenv()

    assert ECNUConfig.ECNU_USERNAME.value == "from-chatarch"
    assert ECNUConfig.ECNU_PASSWORD.value == "secret"
    assert ECNUConfig.ECNU_BASE_URL.value == "https://example.invalid"


def test_ecnu_config_test_does_not_raise(capsys):
    ECNUConfig.test()

    output = capsys.readouterr().out
    assert "Testing ECNU" in output
    assert "Config loaded" in output


def test_redact_state_masks_cookies_and_login_bootstrap_secrets():
    redacted = redact_state(
        {
            "cookies": {"PHPSESSID_8800": "secret-cookie"},
            "login_bootstrap": {"csrf_token": "secret-token", "csrf_param": "_csrf"},
        }
    )

    assert redacted["cookies"] == {"PHPSESSID_8800": "***"}
    assert redacted["login_bootstrap"]["csrf_token"] == "***"
    assert redacted["login_bootstrap"]["csrf_param"] == "***"


def test_format_network_auth_check_displays_login_info():
    result = NetworkAuthResult(
        action="check",
        success=True,
        returncode=0,
        stdout="",
        stderr="",
        redacted_command="python-http check",
        online=True,
        account="student",
        username="student",
        backend="python",
    )

    summary = format_network_auth_result(result)

    assert "Check OK." in summary
    assert "Online: true" in summary
    assert "Account: student" in summary
    assert "Username: student" in summary
