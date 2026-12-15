"""Stable result fields and distribution contents for campus-network access."""

from pathlib import Path

import chatecnu
from chatecnu.network_auth import NetworkAuthResult, redact_text


def test_network_result_preserves_json_fields_and_python_default():
    result = NetworkAuthResult(
        action="check", success=True, returncode=0, stdout="", stderr="",
        redacted_command="python-http check", online=True, account="fixture", username="fixture",
    )
    assert result.to_dict() == {
        "action": "check",
        "success": True,
        "returncode": 0,
        "stdout": "",
        "stderr": "",
        "redacted_command": "python-http check",
        "online": True,
        "account": "fixture",
        "username": "fixture",
        "skipped": False,
        "backend": "python",
    }


def test_response_redaction_removes_all_resolved_secrets_and_ignores_empty_values():
    text = "first=fixture-one second=fixture-two again=fixture-one"
    assert redact_text(text, ("fixture-one", "", "fixture-two")) == (
        "first=<redacted> second=<redacted> again=<redacted>"
    )


def test_package_does_not_bundle_auth_client():
    package_dir = Path(chatecnu.__file__).parent
    assert not list(package_dir.rglob("auth_client"))
    root = Path(__file__).resolve().parents[1]
    for path in (root / "pyproject.toml", root / "MANIFEST.in"):
        if path.exists():
            assert "auth_client" not in path.read_text(encoding="utf-8")
