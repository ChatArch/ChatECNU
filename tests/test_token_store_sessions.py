import json

import pytest
import requests
from click.testing import CliRunner
from chatenv import EnvStore, TokenRefreshResult, TokenStore
import chatenv.token_refreshers as chatenv_refreshers
from chatenv.token_refreshers import refresh_token

from chatecnu.cli import main
from chatecnu.config import ECNUConfig
from chatecnu.ecnu.portal import BASE_URL, HOME_PATH, SAMPLE_HOME_HTML, PortalClient


def test_ecnu_config_does_not_persist_portal_cookie_in_stable_env_schema():
    assert not hasattr(ECNUConfig, "ECNU_COOKIE")


@pytest.fixture
def readonly_tokens(tmp_path, monkeypatch):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    writes = []

    def deny_write(*args, **kwargs):
        writes.append(True)
        raise PermissionError("read-only token store")

    monkeypatch.setattr(TokenStore, "write", deny_write)
    return TokenStore(), writes


@pytest.mark.parametrize("command", ["info", "user"])
def test_missing_session_suggests_login_without_writing(command, readonly_tokens, monkeypatch):
    store, writes = readonly_tokens
    monkeypatch.setattr(requests.Session, "get", lambda *a, **kw: pytest.fail("no session"))
    result = CliRunner().invoke(main, ["home", command])
    assert result.exit_code == 1
    assert "chatecnu home login" in result.output
    assert writes == []
    assert not store.tokens_dir.exists()


def test_malformed_token_is_read_only_by_chatenv(readonly_tokens, monkeypatch):
    store, writes = readonly_tokens
    path = store.token_path("ECNU", "campus")
    path.parent.mkdir(parents=True)
    path.write_text("{broken", encoding="utf-8")
    monkeypatch.setattr(requests.Session, "get", lambda *a, **kw: pytest.fail("no session"))
    result = CliRunner().invoke(main, ["-e", "campus", "home", "info"])
    assert result.exit_code == 1
    assert "chatecnu -e campus home login" in result.output
    assert path.read_text() == "{broken"
    assert writes == []


@pytest.mark.parametrize("redirect", [True, False])
def test_home_info_reads_named_token_without_saving_response_cookies(readonly_tokens, monkeypatch, redirect):
    store, writes = readonly_tokens
    path = store.token_path("ECNU", "campus")
    path.parent.mkdir(parents=True)
    data = json.dumps({"values": {"cookies": {"sid": "stored-cookie"}}})
    path.write_text(data, encoding="utf-8")
    seen = []

    def get(session, url, **kwargs):
        seen.append((url, session.cookies.get("sid")))
        session.cookies.set("sid", "new-cookie")
        response = requests.Response()
        response.status_code = 200
        response.url = BASE_URL + "/login" if redirect else url
        response.encoding = "utf-8"
        response._content = SAMPLE_HOME_HTML.encode()
        return response

    monkeypatch.setattr(requests.Session, "get", get)
    result = CliRunner().invoke(main, ["-e", "campus", "home", "info", "--json"])
    assert seen == [(BASE_URL + HOME_PATH, "stored-cookie")]
    assert writes == []
    assert path.read_text() == data
    assert "stored-cookie" not in result.output and "new-cookie" not in result.output
    if redirect:
        assert result.exit_code == 1
        assert "chatecnu -e campus home login" in result.output
    else:
        assert result.exit_code == 0, result.output
        assert json.loads(result.output)["user_info"]["姓名"] == "Test User"


def test_explicit_session_save_still_reports_permission_errors(readonly_tokens):
    store, writes = readonly_tokens
    client = PortalClient(BASE_URL, store.token_path("ECNU"), token_store=store)
    with pytest.raises(PermissionError, match="read-only token store"):
        client.reset_login_session()
    assert writes == [True]


def test_legacy_state_file_stays_separate_from_token_store(tmp_path, readonly_tokens):
    store, writes = readonly_tokens
    path = tmp_path / "legacy.json"
    path.write_text(json.dumps({"cookies": {"sid": "legacy"}}), encoding="utf-8")
    client = PortalClient(BASE_URL, path, cookie_header="sid=override")
    assert client.session.cookies.get("sid") == "override"
    client.reset_login_session()
    assert json.loads(path.read_text())["cookies"] == {}
    assert not store.tokens_dir.exists() and writes == []


@pytest.mark.parametrize("profile_exists", [True, False])
def test_named_profile_never_borrows_active_or_process_credentials(tmp_path, monkeypatch, profile_exists):
    from chatecnu.ecnu.cli import load_chatenv, resolve_ecnu_config_value

    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    monkeypatch.setenv("ECNU_PASSWORD", "process-secret")
    store = EnvStore(tmp_path / "envs")
    store.save_active(ECNUConfig, {"ECNU_USERNAME": "active", "ECNU_PASSWORD": "active-secret"})
    if profile_exists:
        store.save_profile(ECNUConfig, "campus", {"ECNU_USERNAME": "student"})

    load_chatenv(env_profile="campus")
    assert ECNUConfig.ECNU_USERNAME.value == ("student" if profile_exists else None)
    assert not ECNUConfig.ECNU_PASSWORD.value
    assert not resolve_ecnu_config_value("ECNU_PASSWORD", ECNUConfig.ECNU_PASSWORD, prefer_loaded_chatenv=True)
    assert store.load_active(ECNUConfig)["ECNU_USERNAME"] == "active"


def test_portal_session_state_roundtrips_through_chatenv_token_store(tmp_path):
    from chatecnu.ecnu.session_tokens import (
        ECNU_PORTAL_TOKEN_TYPE,
        load_portal_session_state,
        portal_session_status,
        save_portal_session_state,
    )

    store = TokenStore(tokens_dir=tmp_path / "tokens")
    state = {
        "base_url": "https://login.ecnu.edu.cn:8800",
        "username": "student001",
        "authenticated_at": "2026-08-11T12:34:56",
        "cookies": {"PHPSESSID_8800": "secret-cookie"},
        "login_bootstrap": {"csrf_param": "_csrf-8800", "csrf_token": "secret-csrf"},
    }

    written = save_portal_session_state(
        state,
        env_profile="RexWzh",
        token_store=store,
        source="login",
    )

    assert written["service"] == "ECNU"
    assert written["profile"] == "RexWzh"
    assert written["token_type"] == ECNU_PORTAL_TOKEN_TYPE
    assert written["token_present"] is True
    assert written["summary"] == {
        "base_url": "https://login.ecnu.edu.cn:8800",
        "username": "student001",
        "authenticated_at": "2026-08-11T12:34:56",
        "cookie_count": 1,
        "has_login_bootstrap": True,
    }
    assert "secret-cookie" not in json.dumps(written)
    assert "secret-csrf" not in json.dumps(written)

    assert load_portal_session_state(env_profile="RexWzh", token_store=store) == state
    status = portal_session_status(env_profile="RexWzh", token_store=store)
    assert status["token_file"].endswith("tokens/ECNU/RexWzh.json")
    assert status["summary"]["cookie_count"] == 1


def test_home_status_reads_profile_token_store_and_redacts_session_values(tmp_path, monkeypatch):
    chatarch_home = tmp_path / "chatarch"
    monkeypatch.setenv("CHATARCH_HOME", str(chatarch_home))
    env_file = chatarch_home / "envs" / "ECNU" / "RexWzh.env"
    env_file.parent.mkdir(parents=True)
    env_file.write_text("ECNU_BASE_URL='https://login.ecnu.edu.cn:8800'\n", encoding="utf-8")
    TokenStore(home=chatarch_home).write(
        "ECNU",
        "RexWzh",
        values={
            "base_url": "https://login.ecnu.edu.cn:8800",
            "username": "student001",
            "authenticated_at": "2026-08-11T12:34:56",
            "cookies": {"PHPSESSID_8800": "secret-cookie"},
            "login_bootstrap": {"csrf_param": "_csrf-8800", "csrf_token": "secret-csrf"},
        },
        token_type="portal_session",
        summary={
            "base_url": "https://login.ecnu.edu.cn:8800",
            "username": "student001",
            "authenticated_at": "2026-08-11T12:34:56",
            "cookie_count": 1,
            "has_login_bootstrap": True,
        },
        source="test",
    )

    result = CliRunner().invoke(main, ["-e", "RexWzh", "home", "status", "--json"])

    assert result.exit_code == 0, result.output
    data = json.loads(result.output)
    assert data["username"] == "student001"
    assert data["cookies"] == {"PHPSESSID_8800": "***"}
    assert data["token_profile"] == "RexWzh"
    assert data["token_type"] == "portal_session"
    assert data["token_file"].endswith("tokens/ECNU/RexWzh.json")
    assert "secret-cookie" not in result.output
    assert "secret-csrf" not in result.output


def test_cookie_header_command_is_disabled_instead_of_printing_raw_cookie(tmp_path):
    state_file = tmp_path / "legacy-session.json"
    state_file.write_text(
        json.dumps({"cookies": {"PHPSESSID_8800": "secret-cookie"}}),
        encoding="utf-8",
    )

    result = CliRunner().invoke(main, ["--state-file", str(state_file), "home", "cookie-header"])

    assert result.exit_code != 0
    assert "secret-cookie" not in result.output
    assert "disabled" in result.output.lower()


def _save_ecnu_profile(env_store: EnvStore, name: str = "RexWzh") -> None:
    env_store.save_profile(
        ECNUConfig,
        name,
        {
            "ECNU_BASE_URL": "https://login.ecnu.edu.cn:8800",
            "ECNU_USERNAME": "student001",
            "ECNU_PASSWORD": "secret-password-fixture",
        },
    )


def _save_active_ecnu_profile(env_store: EnvStore) -> None:
    env_store.save_active(
        ECNUConfig,
        {
            "ECNU_BASE_URL": "https://login.ecnu.edu.cn:8800",
            "ECNU_USERNAME": "active-student",
            "ECNU_PASSWORD": "active-secret-password-fixture",
        },
    )


def test_refresh_chatenv_token_uses_matching_stable_profile_without_writing_store(tmp_path, monkeypatch):
    from chatecnu.ecnu import session_tokens

    home = tmp_path / "chatarch"
    env_store = EnvStore(home / "envs")
    _save_ecnu_profile(env_store)
    captured: dict[str, object] = {}

    class FakePortalClient:
        def __init__(self, *, base_url, state_file, cookie_header=None, timeout=20, token_store=None, token_profile=None):
            captured.update(
                {
                    "base_url": base_url,
                    "state_file": str(state_file),
                    "cookie_header": cookie_header,
                    "timeout": timeout,
                    "token_store": token_store,
                    "token_profile": token_profile,
                }
            )
            self.state: dict[str, object] = {}

        def login_auto(self, username, password, sms_code, rounds, topk, captcha_path):
            captured.update(
                {
                    "username": username,
                    "password": password,
                    "sms_code": sms_code,
                    "rounds": rounds,
                    "topk": topk,
                    "captcha_path": str(captcha_path),
                }
            )
            self.state = {
                "base_url": "https://login.ecnu.edu.cn:8800",
                "username": username,
                "authenticated_at": "2026-08-11T12:34:56",
                "cookies": {"PHPSESSID_8800": "secret-cookie"},
                "login_bootstrap": {"csrf_param": "_csrf-8800", "csrf_token": "secret-csrf"},
            }
            return {"success": True, "requires_sms": False}

    monkeypatch.setattr(session_tokens, "_refresh_portal_client_class", lambda: FakePortalClient)

    result = session_tokens.refresh_chatenv_token(
        service="ECNU",
        profile="RexWzh",
        home=home,
        env_store=env_store,
    )

    assert result.token_type == "portal_session"
    assert result.values["cookies"] == {"PHPSESSID_8800": "secret-cookie"}
    assert result.summary == {
        "base_url": "https://login.ecnu.edu.cn:8800",
        "username": "student001",
        "authenticated_at": "2026-08-11T12:34:56",
        "cookie_count": 1,
        "has_login_bootstrap": True,
    }
    assert "secret-cookie" not in json.dumps(result.summary)
    assert "secret-csrf" not in json.dumps(result.summary)
    assert captured["token_store"] is None
    assert captured["token_profile"] == "RexWzh"
    assert captured["password"] == "secret-password-fixture"
    assert captured["rounds"] == 3
    assert captured["topk"] == 5
    assert not TokenStore(home=home).token_path("ECNU", "RexWzh").exists()


def test_refresh_chatenv_token_default_uses_active_env_profile(tmp_path, monkeypatch):
    from chatecnu.ecnu import session_tokens

    home = tmp_path / "chatarch"
    env_store = EnvStore(home / "envs")
    _save_active_ecnu_profile(env_store)
    captured: dict[str, object] = {}

    class ActivePortalClient:
        def __init__(self, **kwargs):
            captured.update(kwargs)
            self.state: dict[str, object] = {}

        def login_auto(self, username, password, sms_code, rounds, topk, captcha_path):
            captured.update({"username": username, "password": password})
            self.state = {
                "base_url": "https://login.ecnu.edu.cn:8800",
                "username": username,
                "authenticated_at": "2026-08-11T13:00:00",
                "cookies": {"PHPSESSID_8800": "active-secret-cookie"},
            }
            return {"success": True, "requires_sms": False}

    monkeypatch.setattr(session_tokens, "_refresh_portal_client_class", lambda: ActivePortalClient)

    result = session_tokens.refresh_chatenv_token(
        service="ECNU",
        profile="default",
        home=home,
        env_store=env_store,
    )

    assert result.token_type == "portal_session"
    assert result.summary["username"] == "active-student"
    assert captured["token_profile"] == "default"
    assert captured["username"] == "active-student"
    assert captured["password"] == "active-secret-password-fixture"
    assert not TokenStore(home=home).token_path("ECNU", "default").exists()


def test_refresh_chatenv_token_fails_without_matching_stable_profile(tmp_path):
    from chatecnu.ecnu.session_tokens import refresh_chatenv_token

    home = tmp_path / "chatarch"
    env_store = EnvStore(home / "envs")

    with pytest.raises(ValueError, match="profile not found"):
        refresh_chatenv_token(service="ECNU", profile="RexWzh", home=home, env_store=env_store)


def test_refresh_chatenv_token_fails_closed_when_auto_login_requires_sms(tmp_path, monkeypatch):
    from chatecnu.ecnu import session_tokens

    home = tmp_path / "chatarch"
    env_store = EnvStore(home / "envs")
    _save_ecnu_profile(env_store)

    class SmsPortalClient:
        def __init__(self, **kwargs):
            self.state = {"cookies": {"PHPSESSID_8800": "secret-cookie"}}

        def login_auto(self, username, password, sms_code, rounds, topk, captcha_path):
            return {"success": False, "requires_sms": True, "message": "SMS verification is required"}

    monkeypatch.setattr(session_tokens, "_refresh_portal_client_class", lambda: SmsPortalClient)

    with pytest.raises(ValueError, match="requires SMS") as exc_info:
        session_tokens.refresh_chatenv_token(service="ECNU", profile="RexWzh", home=home, env_store=env_store)
    assert "secret-cookie" not in str(exc_info.value)


def test_chat_env_refresh_writes_ecnu_provider_result(tmp_path, monkeypatch):
    home = tmp_path / "chatarch"
    env_store = EnvStore(home / "envs")
    _save_ecnu_profile(env_store)

    def fake_provider(**kwargs):
        return TokenRefreshResult(
            values={
                "base_url": "https://login.ecnu.edu.cn:8800",
                "username": "student001",
                "authenticated_at": "2026-08-11T12:34:56",
                "cookies": {"PHPSESSID_8800": "secret-cookie"},
                "login_bootstrap": {"csrf_token": "secret-csrf"},
            },
            token_type="portal_session",
            summary={
                "base_url": "https://login.ecnu.edu.cn:8800",
                "username": "student001",
                "authenticated_at": "2026-08-11T12:34:56",
                "cookie_count": 1,
                "has_login_bootstrap": True,
            },
        )

    chatenv_refreshers.clear_token_refreshers()
    monkeypatch.setitem(chatenv_refreshers._token_refreshers, "ecnu", fake_provider)
    monkeypatch.setattr(chatenv_refreshers, "_loaded", True)

    status = refresh_token("ECNU", "RexWzh", home=home, env_store=env_store)

    assert status["service"] == "ECNU"
    assert status["profile"] == "RexWzh"
    assert status["token_type"] == "portal_session"
    assert status["token_present"] is True
    assert status["source"] == "refresh"
    assert status["summary"]["cookie_count"] == 1
    dumped = json.dumps(status)
    assert "secret-cookie" not in dumped
    assert "secret-csrf" not in dumped


@pytest.mark.parametrize("root, local, selected", [
    ([], [], "default"),
    (["-e", "campus"], [], "campus"),
    ([], ["-e", "campus"], "campus"),
    ([], ["--env", "campus"], "campus"),
    (["--env", "campus"], ["--profile", "campus"], "campus"),
])
def test_home_login_selects_one_profile_for_credentials_url_and_token(tmp_path, monkeypatch, root, local, selected):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    monkeypatch.setenv("ECNU_PASSWORD", "from-process")
    store = EnvStore(tmp_path / "envs")
    active = store.save_active(ECNUConfig, {
        "ECNU_USERNAME": "default", "ECNU_PASSWORD": "default-pw", "ECNU_BASE_URL": "https://default.invalid",
    })
    original = active.read_bytes()
    store.save_profile(ECNUConfig, "campus", {
        "ECNU_USERNAME": "campus", "ECNU_PASSWORD": "campus-pw", "ECNU_BASE_URL": "https://campus.invalid",
    })
    if selected == "campus":
        monkeypatch.setattr(EnvStore, "load_active", lambda *a: pytest.fail("unexpected active profile read"))

    def login_auto(client, username, password, **kwargs):
        assert (username, password) == (selected, f"{selected}-pw")
        assert client.base_url == f"https://{selected}.invalid"
        client._save_state({"username": username})
        return {"success": True, "attempts": [{"attempts": [{"candidate": "private-code"}]}]}

    monkeypatch.setattr(PortalClient, "login_auto", login_auto)
    result = CliRunner().invoke(main, [*root, "home", "login", *local, "-I"])
    assert result.exit_code == 0, result.output
    assert "Login succeeded" in result.output and "private-code" not in result.output
    assert [t["profile"] for t in TokenStore().list_tokens("ECNU")] == [selected]
    assert active.read_bytes() == original


@pytest.mark.parametrize("command", ["info", "user", "status", "logout"])
def test_home_command_uses_local_profile_option(command, readonly_tokens, monkeypatch):
    store, writes = readonly_tokens
    result = CliRunner().invoke(main, ["home", command, "--env", "campus", "--json"])
    if command == "status":
        assert result.exit_code == 0, result.output
        assert json.loads(result.output)["token_profile"] == "campus"
    else:
        assert result.exit_code == 1 and "chatecnu -e campus home login" in result.output
    assert not writes and not store.tokens_dir.exists()


@pytest.mark.parametrize("args", [
    ["-e", "first", "home", "login", "--env", "second"],
    ["--env-file", "other.env", "home", "info", "-e", "campus"],
    ["home", "status", "-e", "../other"],
    ["home", "login", "-e", ""],
])
def test_invalid_or_conflicting_selectors_fail_before_use(args, readonly_tokens):
    store, writes = readonly_tokens
    result = CliRunner().invoke(main, args)
    assert result.exit_code == 2, result.output
    assert not writes and not store.tokens_dir.exists()


@pytest.mark.parametrize("group", ["home", "net"])
def test_login_requires_password_from_selected_profile(tmp_path, monkeypatch, group):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    monkeypatch.setenv("ECNU_PASSWORD", "from-process")
    store = EnvStore(tmp_path / "envs")
    _save_active_ecnu_profile(store)
    store.save_profile(ECNUConfig, "campus", {"ECNU_USERNAME": "only-user"})
    monkeypatch.setattr(requests.Session, "request", lambda *a, **k: pytest.fail("unexpected request"))
    result = CliRunner().invoke(main, ["-e", "campus", group, "login", "-I"])
    assert result.exit_code != 0 and "password" in result.output.lower()
    assert "from-process" not in result.output and "active-secret" not in result.output
    assert not TokenStore().tokens_dir.exists()


def test_login_denied_store_returns_error_before_network(readonly_tokens):
    _, writes = readonly_tokens
    result = CliRunner().invoke(main, ["home", "login", "-e", "campus", "--username", "test",
                                      "--password", "dummy-pw", "-I"])
    assert result.exit_code == 1 and "read-only token store" in result.output
    assert "dummy-pw" not in result.output and writes == [True]


@pytest.mark.parametrize("success, sms", [(True, False), (False, True), (False, False)])
def test_login_cli_only_reports_outcome(tmp_path, monkeypatch, success, sms):
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    _save_ecnu_profile(EnvStore(tmp_path / "envs"), "campus")
    monkeypatch.setattr(PortalClient, "login_auto", lambda *args, **kwargs: {
        "success": success, "requires_sms": sms, "aborted": not (success or sms),
        "message": "private-response", "login_result": {"validate_user": {"message": "private-response"}},
        "attempts": [{"candidates": ["private-captcha"], "attempts": [{"candidate": "private-captcha"}]}],
    })
    args = ["home", "login", "--profile", "campus", "-I"]
    human = CliRunner().invoke(main, args)
    data = CliRunner().invoke(main, [*args, "--json"])
    assert human.exit_code == data.exit_code == 0
    assert "private-" not in human.output and "secret-" not in human.output
    assert ("SMS verification" in human.output) == sms
    assert json.loads(data.output) == {
        "success": success, "requires_sms": sms, "aborted": not (success or sms),
        "rounds": 1, "captcha_attempts": 1,
    }


@pytest.mark.parametrize("changed", [{"ECNU_USERNAME": "another-user"}, {"ECNU_BASE_URL": "https://other.invalid"}])
def test_changed_profile_does_not_reuse_old_session(tmp_path, monkeypatch, readonly_tokens, changed):
    store, writes = readonly_tokens
    EnvStore(tmp_path / "envs").save_profile(ECNUConfig, "campus", changed)
    path = store.token_path("ECNU", "campus")
    path.parent.mkdir(parents=True)
    data = json.dumps({"values": {"username": "student", "base_url": BASE_URL, "cookies": {"sid": "old"}}})
    path.write_text(data)
    monkeypatch.setattr(requests.Session, "request", lambda *a, **k: pytest.fail("stale session"))
    result = CliRunner().invoke(main, ["home", "info", "-e", "campus"])
    assert result.exit_code == 1 and "chatecnu -e campus home login" in result.output
    assert not writes and path.read_text() == data


def test_filtered_log_lookup_is_read_only_on_unauthorized_response(readonly_tokens, monkeypatch):
    store, writes = readonly_tokens
    client = PortalClient(BASE_URL, store.token_path("ECNU"), token_store=store)
    monkeypatch.setattr(client, "fetch_csrf", lambda path: ("field", "dummy", ""))
    response = requests.Response()
    response.status_code = 401
    monkeypatch.setattr(client.session, "post", lambda *a, **kw: response)
    with pytest.raises(RuntimeError, match="chatecnu home login"):
        client.auth_logs("2026-01-01", None, 5)
    assert not writes


def test_named_profile_keeps_literal_values_for_login_and_refresh(tmp_path, monkeypatch):
    from chatecnu.ecnu.cli import load_chatenv
    from chatecnu.ecnu.session_tokens import _load_refresh_profile_values

    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path))
    monkeypatch.setenv("ECNU_PASSWORD", "from-process")
    store = EnvStore(tmp_path / "envs")
    store.save_profile(ECNUConfig, "campus", {"ECNU_PASSWORD": "${ECNU_PASSWORD}"})
    load_chatenv("campus")
    _, values = _load_refresh_profile_values("campus", env_store=store)
    assert ECNUConfig.ECNU_PASSWORD.value == values["ECNU_PASSWORD"] == "${ECNU_PASSWORD}"


def test_named_default_env_does_not_share_the_active_session(tmp_path, readonly_tokens):
    store, writes = readonly_tokens
    _save_ecnu_profile(EnvStore(tmp_path / "envs"), "default")
    result = CliRunner().invoke(main, ["home", "login", "-e", "default", "-I"])
    assert result.exit_code == 2 and "default" in result.output
    assert not writes and not store.tokens_dir.exists()


def test_optional_env_extension_uses_the_same_token_name(readonly_tokens):
    result = CliRunner().invoke(main, ["home", "status", "-e", "campus.env", "--json"])
    assert result.exit_code == 0
    assert json.loads(result.output)["token_profile"] == "campus"
