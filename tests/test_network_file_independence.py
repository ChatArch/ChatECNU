"""The HTTP client gets its endpoint and AC ID from the selected ChatEnv configuration."""

import click
import pytest
from chatenv import EnvStore

from chatecnu.config import ECNUConfig
from chatecnu.ecnu.cli import load_chatenv, make_network_auth_client
from chatecnu.network_http import PythonNetworkAuthClient


@pytest.fixture
def store(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    for field in ECNUConfig.get_fields().values():
        monkeypatch.delenv(field.env_key, raising=False)
        monkeypatch.setattr(field, "value", field.default)
    return EnvStore(tmp_path / "chatarch" / "envs")


def test_obsolete_settings_do_not_override_http_defaults(store, tmp_path, monkeypatch):
    obsolete = {
        "ECNU_NETWORK_BACKEND": "binary",
        "ECNU_AUTH_CLIENT": str(tmp_path / "unused"),
        "ECNU_AUTH_SETTING_FILE": str(tmp_path / ".auth-setting"),
    }
    (tmp_path / ".auth-setting").write_text("unused", encoding="utf-8")
    for key, value in obsolete.items():
        monkeypatch.setenv(key, value)
        assert not hasattr(ECNUConfig, key)
    path = store.save_active(ECNUConfig, obsolete)
    original = path.read_bytes()
    load_chatenv()
    client = make_network_auth_client()
    assert isinstance(client, PythonNetworkAuthClient)
    assert client.base_url == "https://login.ecnu.edu.cn" and client.acid == 1
    assert path.read_bytes() == original


def test_named_network_endpoint_is_isolated_from_active_and_process_values(store, monkeypatch):
    values = {"ECNU_NETWORK_BASE_URL": "https://campus.example", "ECNU_NETWORK_AC_ID": "7"}
    store.save_profile(ECNUConfig, "campus", values)
    store.save_active(ECNUConfig, {"ECNU_NETWORK_BASE_URL": "https://active.example", "ECNU_NETWORK_AC_ID": "2"})
    monkeypatch.setenv("ECNU_NETWORK_BASE_URL", "https://process.example")
    monkeypatch.setenv("ECNU_NETWORK_AC_ID", "3")

    load_chatenv(env_profile="campus")
    client = make_network_auth_client(prefer_loaded_chatenv=True)
    assert client.base_url == "https://campus.example" and client.acid == 7


def test_network_endpoint_uses_process_values_without_named_profile(store, monkeypatch):
    monkeypatch.setenv("ECNU_NETWORK_BASE_URL", "https://portal.example")
    monkeypatch.setenv("ECNU_NETWORK_AC_ID", "7")
    load_chatenv()
    client = make_network_auth_client()
    assert client.base_url == "https://portal.example" and client.acid == 7


@pytest.mark.parametrize("acid", ["0", "-1", "garbage", "1.5"])
def test_invalid_ac_id_fails_before_network(store, monkeypatch, acid):
    monkeypatch.setenv("ECNU_NETWORK_AC_ID", acid)
    load_chatenv()
    with pytest.raises(click.ClickException):
        make_network_auth_client()
