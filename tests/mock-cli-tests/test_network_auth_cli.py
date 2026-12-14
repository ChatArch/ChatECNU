"""Exercise Click and the Python network client with simulated portal responses."""

from __future__ import annotations

import json
from unittest.mock import patch

import pytest
import requests
from chatenv import EnvStore
from click.testing import CliRunner

from chatecnu.cli import main
from chatecnu.config import ECNUConfig
from chatecnu.network_auth import NetworkAuthResult
from chatecnu.network_http import PythonNetworkAuthClient


ONLINE = '{"error":"ok","user_name":"student"}'
OFFLINE = "not_online_error"


@pytest.fixture(autouse=True)
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    for field in ECNUConfig.get_fields().values():
        monkeypatch.delenv(field.env_key, raising=False)
    monkeypatch.setattr(requests.Session, "request", lambda *a, **kw: pytest.fail("unexpected HTTP request"))
    return EnvStore(tmp_path / "envs")


@pytest.fixture
def status_request():
    with patch.object(PythonNetworkAuthClient, "_get", autospec=True, return_value=ONLINE) as get:
        yield get


@pytest.fixture
def authenticate():
    def success(client, action, username, password=""):
        return NetworkAuthResult(
            action=action, success=True, returncode=0, stdout="", stderr="",
            redacted_command=f"python-http {action}", online=action == "login", backend="python",
        )

    with patch.object(PythonNetworkAuthClient, "_authenticate", autospec=True, side_effect=success) as auth:
        yield auth


def test_net_help_advertises_only_supported_commands():
    result = CliRunner().invoke(main, ["net", "--help"])
    assert result.exit_code == 0, result.output
    for command in ("autologin", "check", "login", "logout"):
        assert f"  {command} " in result.output
    assert "ensure-login" not in result.output
    assert "  install " not in result.output


def test_removed_network_installer_is_not_callable(tmp_path):
    result = CliRunner().invoke(main, ["net", "install", "--help"])
    assert result.exit_code == 2
    assert "No such command 'install'" in result.output
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("command", ["login", "autologin", "ensure-login", "check", "logout"])
@pytest.mark.parametrize("option", ["--auth-client=unused", "--setting-file=unused", "--allow-argv-password"])
def test_network_commands_reject_removed_options(command, option):
    result = CliRunner().invoke(main, ["net", command, option, "--help"])
    assert result.exit_code == 2
    assert "No such option" in result.output and option.split("=")[0] in result.output


def test_network_check_without_credentials_ignores_obsolete_settings(store, status_request):
    store.save_active(ECNUConfig, {
        "ECNU_NETWORK_BACKEND": "binary",
        "ECNU_AUTH_CLIENT": "/missing/client",
        "ECNU_AUTH_SETTING_FILE": "/missing/settings",
    })
    result = CliRunner().invoke(main, ["net", "check", "--json"])
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["action"] == "check" and payload["success"] is True
    assert payload["online"] is True and payload["username"] == "student"
    assert payload["backend"] == "python" and payload["redacted_command"] == "python-http check"
    status_request.assert_called_once()


@pytest.mark.parametrize("username", [None, "explicit-user"])
def test_network_logout_uses_current_or_explicit_username(status_request, authenticate, username):
    args = ["--username", username] if username else []
    result = CliRunner().invoke(main, ["net", "logout", *args, "-I"])
    assert result.exit_code == 0, result.output
    assert "Logout OK." in result.output
    assert status_request.call_count == (0 if username else 1)
    assert authenticate.call_args.args[1:] == ("logout", username or "student")


def test_network_login_with_explicit_inputs(authenticate):
    result = CliRunner().invoke(main, [
        "net", "login", "--username", "student", "--password", "secret-value", "--json", "-I",
    ])
    assert result.exit_code == 0, result.output
    assert "secret-value" not in result.output
    payload = json.loads(result.output)
    assert payload["success"] is True and payload["action"] == "login"
    assert payload["backend"] == "python" and payload["redacted_command"] == "python-http login"
    assert authenticate.call_args.args[1:] == ("login", "student", "secret-value")


@pytest.mark.parametrize("command", ["autologin", "ensure-login"])
@pytest.mark.parametrize("status", [ONLINE, OFFLINE, "unknown"])
def test_network_autologin_preserves_action_and_logs_in_only_when_offline(
    store, status_request, authenticate, command, status,
):
    store.save_active(ECNUConfig, {"ECNU_USERNAME": "student", "ECNU_PASSWORD": "fake-secret"})
    status_request.return_value = status
    result = CliRunner().invoke(main, ["net", command, "--json", "-I"])
    assert result.exit_code == (1 if status == "unknown" else 0), result.output
    assert "fake-secret" not in result.output
    payload = json.loads(result.output)
    assert payload["action"] == command and payload["backend"] == "python"
    assert payload["success"] is (status != "unknown")
    assert payload["skipped"] is (status == ONLINE)
    status_request.assert_called_once()
    if status == OFFLINE:
        assert authenticate.call_args.args[1:] == ("login", "student", "fake-secret")
    else:
        authenticate.assert_not_called()


@pytest.mark.parametrize("json_output", [False, True])
@pytest.mark.parametrize("command", ["login", "autologin"])
def test_failed_authentication_masks_all_diagnostics(
    store, status_request, authenticate, command, json_output,
):
    store.save_active(ECNUConfig, {"ECNU_USERNAME": "student", "ECNU_PASSWORD": "fake-secret"})
    status_request.return_value = OFFLINE
    authenticate.side_effect = None
    authenticate.return_value = NetworkAuthResult(
        action="login", success=False, returncode=1, backend="python",
        stdout="debug fake-secret", stderr="rejected fake-secret", redacted_command="python-http fake-secret",
    )
    options = ["--json"] if json_output else []
    result = CliRunner().invoke(main, ["net", command, "-I", *options])
    assert result.exit_code == 1, result.output
    assert "fake-secret" not in result.output
    if json_output:
        payload = json.loads(result.output)
        assert payload["success"] is False and payload["returncode"] == 1
        for field in ("stdout", "stderr", "redacted_command"):
            assert "<redacted>" in payload[field]
    else:
        assert result.output.strip() == "Network authentication failed."


def test_network_auth_cli_process_env_overrides_default_active_chatenv(monkeypatch, store, authenticate):
    monkeypatch.setenv("ECNU_USERNAME", "process-user")
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    store.save_active(ECNUConfig, {"ECNU_USERNAME": "profile-user", "ECNU_PASSWORD": "profile-secret"})
    result = CliRunner().invoke(main, ["net", "login", "--json", "-I"])
    assert result.exit_code == 0, result.output
    assert authenticate.call_args.args[1:] == ("login", "process-user", "process-secret")
    assert "secret" not in result.output


@pytest.mark.parametrize("command", ["login", "autologin"])
@pytest.mark.parametrize("option", ["-e", "--env", "--profile"])
def test_network_login_uses_only_selected_profile(
    monkeypatch, store, status_request, authenticate, command, option,
):
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    monkeypatch.setenv("ECNU_NETWORK_BASE_URL", "https://process.invalid")
    store.save_profile(ECNUConfig, "campus", {
        "ECNU_USERNAME": "student", "ECNU_PASSWORD": "named-secret",
        "ECNU_NETWORK_BASE_URL": "https://profile.invalid", "ECNU_NETWORK_AC_ID": "7",
    })
    monkeypatch.setattr(EnvStore, "load_active", lambda *a: pytest.fail("unexpected active read"))
    status_request.return_value = OFFLINE
    result = CliRunner().invoke(main, ["net", command, option, "campus", "-I"])
    assert result.exit_code == 0, result.output
    client, *args = authenticate.call_args.args
    assert (client.base_url, client.acid) == ("https://profile.invalid", 7)
    assert args == ["login", "student", "named-secret"]
    assert "secret" not in result.output


@pytest.mark.parametrize("command", ["login", "autologin"])
def test_network_login_incomplete_profile_fails_before_connecting(monkeypatch, store, command):
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    store.save_active(ECNUConfig, {"ECNU_PASSWORD": "active-secret"})
    store.save_profile(ECNUConfig, "campus", {"ECNU_USERNAME": "student"})
    result = CliRunner().invoke(main, ["net", command, "-e", "campus", "-I"])
    assert result.exit_code != 0 and "password" in result.output.lower()
    assert "secret" not in result.output


@pytest.mark.parametrize("command", ["login", "autologin"])
def test_network_profile_conflict_is_a_usage_error(tmp_path, command):
    result = CliRunner().invoke(main, ["-e", "first", "net", command, "-e", "second"])
    assert result.exit_code == 2 and "不一致" in result.output
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("command", ["check", "logout"])
def test_network_session_commands_keep_root_selector_only(store, status_request, authenticate, command):
    store.save_profile(ECNUConfig, "campus", {"ECNU_USERNAME": "profile-user"})
    result = CliRunner().invoke(main, ["net", command, "-e", "campus"])
    assert result.exit_code == 2
    status_request.assert_not_called()
    authenticate.assert_not_called()
    result = CliRunner().invoke(main, ["-e", "campus", "net", command, "--json"])
    assert result.exit_code == 0, result.output
    assert json.loads(result.output)["action"] == command
    if command == "logout":
        assert authenticate.call_args.args[1:] == ("logout", "profile-user")
    else:
        status_request.assert_called_once()
