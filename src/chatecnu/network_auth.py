"""Credentials, results and redaction for campus network requests."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal, Sequence


@dataclass(frozen=True)
class NetworkAuthCredentials:
    """Credentials for ECNU campus-network authentication."""

    username: str
    password: str


@dataclass(frozen=True)
class NetworkAuthResult:
    """Result of a campus network request."""

    action: str
    success: bool
    returncode: int
    stdout: str
    stderr: str
    redacted_command: str
    online: bool | None = None
    account: str | None = None
    username: str | None = None
    skipped: bool = False
    backend: Literal["python"] = "python"

    def to_dict(self) -> dict[str, object]:
        """Return a JSON-serializable, secret-safe result mapping."""

        return asdict(self)


def redact_text(text: str, secret_values: Sequence[str]) -> str:
    """Redact exact resolved secret values from response text."""

    redacted = text
    for secret in secret_values:
        if secret:
            redacted = redacted.replace(secret, "<redacted>")
    return redacted


__all__ = ["NetworkAuthCredentials", "NetworkAuthResult", "redact_text"]
