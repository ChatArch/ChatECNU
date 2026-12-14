from __future__ import annotations

import json

import pytest
from chatenv import EnvStore
from click.testing import CliRunner

from chatecnu.cli import main
from chatecnu.network_auth import NetworkAuthCredentials, NetworkAuthResult
import chatecnu.ecnu.cli as ecnu_cli


class FakeNetworkAuthClient:
    def __init__(self):
        self.calls = []

    def login(self, credentials):
        self.calls.append(("login", credentials))
        return NetworkAuthResult(
            action="login",
            success=True,
            returncode=0,
            stdout="Login success\n",
            stderr="",
            redacted_command="/opt/ecnu/auth_client -u student -p <redacted> -c auth_setting",
        )

    def ensure_login(self, credentials):
        self.calls.append(("ensure_login", credentials))
        return NetworkAuthResult(
            action="ensure-login",
            success=True,
            returncode=0,
            stdout="Account student is online.\n",
            stderr="",
            redacted_command="/opt/ecnu/auth_client -c auth_setting check",
            online=True,
            skipped=True,
        )

    def check(self):
        self.calls.append(("check", None))
        return NetworkAuthResult(
            action="check",
            success=True,
            returncode=0,
            stdout="Account student is online.\n",
            stderr="",
            redacted_command="/opt/ecnu/auth_client -c auth_setting check",
            online=True,
            skipped=False,
        )

    def logout(self, username):
        self.calls.append(("logout", username))
        return NetworkAuthResult(
            action="logout",
            success=True,
            returncode=0,
            stdout="Logout success\n",
            stderr="",
            redacted_command="/opt/ecnu/auth_client -u student -c auth_setting auth --logout",
        )


def test_net_is_visible_command_and_network_auth_is_removed():
    help_result = CliRunner().invoke(main, ["--help"])
    assert help_result.exit_code == 0, help_result.output
    assert "  net" in help_result.output
    assert "校园网联网。" in help_result.output
    assert "  auth" not in help_result.output
    assert "network-auth" not in help_result.output

    auth_result = CliRunner().invoke(main, ["auth", "--help"])
    assert auth_result.exit_code != 0

    alias_result = CliRunner().invoke(main, ["network-auth", "--help"], prog_name="ecnu")
    assert alias_result.exit_code != 0


def test_network_auth_check_cli_delegates_to_api_without_requiring_password(monkeypatch):
    fake = FakeNetworkAuthClient()
    monkeypatch.setattr(
        ecnu_cli,
        "make_network_auth_client",
        lambda *, auth_client_path, setting_file, allow_argv_password=False, prefer_loaded_chatenv=False: fake,
    )

    result = CliRunner().invoke(
        main,
        [
            "net",
            "check",
            "--auth-client",
            "/opt/ecnu/auth_client",
            "--setting-file",
            "auth_setting",
            "--json",
        ],
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["action"] == "check"
    assert payload["success"] is True
    assert payload["online"] is True
    assert fake.calls == [("check", None)]



def test_network_auth_logout_cli_delegates_to_api_with_shared_username(monkeypatch):
    fake = FakeNetworkAuthClient()
    monkeypatch.setattr(
        ecnu_cli,
        "make_network_auth_client",
        lambda *, auth_client_path, setting_file, allow_argv_password=False, prefer_loaded_chatenv=False: fake,
    )

    result = CliRunner().invoke(
        main,
        [
            "net",
            "logout",
            "--auth-client",
            "/opt/ecnu/auth_client",
            "--setting-file",
            "auth_setting",
            "--username",
            "student",
            "--json",
            "-I",
        ],
    )

    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["action"] == "logout"
    assert payload["success"] is True
    assert fake.calls == [("logout", "student")]

def test_network_auth_login_cli_delegates_to_api_without_printing_password(monkeypatch):
    fake = FakeNetworkAuthClient()
    monkeypatch.setattr(
        ecnu_cli,
        "make_network_auth_client",
        lambda *, auth_client_path, setting_file, allow_argv_password=False, prefer_loaded_chatenv=False: fake,
    )

    result = CliRunner().invoke(
        main,
        [
            "net",
            "login",
            "--auth-client",
            "/opt/ecnu/auth_client",
            "--setting-file",
            "auth_setting",
            "--username",
            "student",
            "--password",
            "secret-value",
            "--allow-argv-password",
            "--json",
            "-I",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "secret-value" not in result.output
    payload = json.loads(result.output)
    assert payload["success"] is True
    assert payload["action"] == "login"
    assert payload["redacted_command"].endswith("-p <redacted> -c auth_setting")
    assert fake.calls == [("login", NetworkAuthCredentials(username="student", password="secret-value"))]


def test_net_help_advertises_only_autologin():
    result = CliRunner().invoke(main, ["net", "--help"])
    assert result.exit_code == 0
    assert "autologin" in result.output and "ensure-login" not in result.output


@pytest.mark.parametrize("command", ["autologin", "ensure-login"])
def test_net_autologin_skips_online_session_and_preserves_json_action(monkeypatch, command):
    fake = FakeNetworkAuthClient()
    monkeypatch.setattr(
        ecnu_cli,
        "make_network_auth_client",
        lambda *, auth_client_path, setting_file, allow_argv_password=False, prefer_loaded_chatenv=False: fake,
    )

    result = CliRunner().invoke(
        main,
        [
            "net",
            command,
            "--auth-client",
            "/opt/ecnu/auth_client",
            "--setting-file",
            "auth_setting",
            "--username",
            "student",
            "--password",
            "secret-value",
            "--allow-argv-password",
            "--json",
            "-I",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "secret-value" not in result.output
    payload = json.loads(result.output)
    assert payload["action"] == command
    assert payload["success"] is True
    assert payload["skipped"] is True
    assert fake.calls == [("ensure_login", NetworkAuthCredentials(username="student", password="secret-value"))]


def test_network_auth_cli_exits_nonzero_on_failed_auth_client_result(monkeypatch):
    class FailingNetworkAuthClient:
        def login(self, credentials):
            return NetworkAuthResult(
                action="login",
                success=False,
                returncode=127,
                stdout="debug argv: -u student -p secret-value\n",
                stderr="auth_client rejected password secret-value",
                redacted_command="/missing/auth_client -u student -p secret-value -c auth_setting",
            )

    monkeypatch.setattr(
        ecnu_cli,
        "make_network_auth_client",
        lambda *, auth_client_path, setting_file, allow_argv_password=False, prefer_loaded_chatenv=False: FailingNetworkAuthClient(),
    )

    result = CliRunner().invoke(
        main,
        [
            "net",
            "login",
            "--auth-client",
            "/missing/auth_client",
            "--setting-file",
            "auth_setting",
            "--username",
            "student",
            "--password",
            "secret-value",
            "--allow-argv-password",
            "--json",
            "-I",
        ],
    )

    assert result.exit_code == 1, result.output
    assert "secret-value" not in result.output
    payload = json.loads(result.output)
    assert payload["success"] is False
    assert payload["returncode"] == 127
    assert payload["stdout"] == "debug argv: -u student -p <redacted>\n"
    assert payload["stderr"] == "auth_client rejected password <redacted>"
    assert payload["redacted_command"].endswith("-p <redacted> -c auth_setting")


def test_network_auth_cli_refuses_argv_password_by_default_without_spawning(monkeypatch):
    monkeypatch.setenv("ECNU_NETWORK_BACKEND", "binary")
    result = CliRunner().invoke(
        main,
        [
            "net",
            "login",
            "--auth-client",
            "/opt/ecnu/auth_client",
            "--setting-file",
            "auth_setting",
            "--username",
            "student",
            "--password",
            "secret-value",
            "--json",
            "-I",
        ],
    )

    assert result.exit_code == 1, result.output
    assert "secret-value" not in result.output
    payload = json.loads(result.output)
    assert payload["success"] is False
    assert payload["returncode"] == 126
    assert "argv" in payload["stderr"]
    assert payload["redacted_command"].endswith("-p <redacted> -c auth_setting")


def test_network_auth_cli_process_env_overrides_default_active_chatenv(monkeypatch, tmp_path):
    fake = FakeNetworkAuthClient()
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    monkeypatch.setenv("ECNU_USERNAME", "process-user")
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    env_file = tmp_path / "chatarch" / "envs" / "ECNU" / ".env"
    env_file.parent.mkdir(parents=True)
    env_file.write_text(
        "ECNU_USERNAME='profile-user'\nECNU_PASSWORD='profile-secret'\nECNU_AUTH_CLIENT='profile-auth-client'\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        ecnu_cli,
        "make_network_auth_client",
        lambda *, auth_client_path, setting_file, allow_argv_password=False, prefer_loaded_chatenv=False: fake,
    )

    result = CliRunner().invoke(
        main,
        [
            "net",
            "login",
            "--allow-argv-password",
            "--json",
            "-I",
        ],
    )

    assert result.exit_code == 0, result.output
    assert fake.calls == [("login", NetworkAuthCredentials(username="process-user", password="process-secret"))]
    assert "process-secret" not in result.output


@pytest.mark.parametrize("command, method", [("login", "login"), ("autologin", "ensure_login")])
@pytest.mark.parametrize("option", ["-e", "--env", "--profile"])
def test_network_login_uses_only_selected_profile(tmp_path, monkeypatch, command, method, option):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    store = EnvStore(tmp_path / "envs")
    store.save_profile(ecnu_cli.ECNUConfig, "campus", {"ECNU_USERNAME": "student", "ECNU_PASSWORD": "named-secret"})
    monkeypatch.setattr(EnvStore, "load_active", lambda *a: pytest.fail("unexpected active read"))
    fake = FakeNetworkAuthClient()
    monkeypatch.setattr(ecnu_cli, "make_network_auth_client", lambda **kwargs: fake)
    result = CliRunner().invoke(main, ["net", command, option, "campus", "-I"])
    assert result.exit_code == 0, result.output
    assert fake.calls == [(method, NetworkAuthCredentials("student", "named-secret"))]
    assert "secret" not in result.output


@pytest.mark.parametrize("command", ["login", "autologin"])
def test_network_login_incomplete_profile_fails_before_connecting(tmp_path, monkeypatch, command):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    store = EnvStore(tmp_path / "envs")
    store.save_active(ecnu_cli.ECNUConfig, {"ECNU_PASSWORD": "active-secret"})
    store.save_profile(ecnu_cli.ECNUConfig, "campus", {"ECNU_USERNAME": "student"})
    monkeypatch.setattr(ecnu_cli, "make_network_auth_client", lambda **kwargs: pytest.fail("unexpected network"))
    result = CliRunner().invoke(main, ["net", command, "-e", "campus", "-I"])
    assert result.exit_code != 0 and "password" in result.output.lower()
    assert "secret" not in result.output


@pytest.mark.parametrize("command", ["login", "autologin", "install"])
def test_network_profile_conflict_is_a_usage_error(tmp_path, monkeypatch, command):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    result = CliRunner().invoke(main, ["-e", "first", "net", command, "-e", "second"])
    assert result.exit_code == 2 and "不一致" in result.output
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("command", ["check", "logout"])
def test_network_session_commands_keep_root_selector_only(tmp_path, monkeypatch, command):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    store = EnvStore(tmp_path / "envs")
    store.save_profile(ecnu_cli.ECNUConfig, "campus", {"ECNU_USERNAME": "student"})
    fake = FakeNetworkAuthClient()
    monkeypatch.setattr(ecnu_cli, "make_network_auth_client", lambda **kwargs: fake)
    result = CliRunner().invoke(main, ["net", command, "-e", "campus"])
    assert result.exit_code == 2 and not fake.calls
    result = CliRunner().invoke(main, ["-e", "campus", "net", command])
    assert result.exit_code == 0, result.output
    assert fake.calls == [(command, "student" if command == "logout" else None)]
