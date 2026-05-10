from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from dataclasses import dataclass
from typing import Any


class AuthError(Exception):
    """Raised when a local workflow credential is missing, invalid, or expired."""


@dataclass(frozen=True)
class Subject:
    subject_id: str
    scopes: frozenset[str]


def _b64_encode(payload: bytes) -> str:
    return base64.urlsafe_b64encode(payload).decode("ascii").rstrip("=")


def _b64_decode(payload: str) -> bytes:
    padding = "=" * (-len(payload) % 4)
    return base64.urlsafe_b64decode(payload + padding)


def issue_local_token(
    subject_id: str,
    scopes: frozenset[str],
    *,
    secret: str,
    ttl_seconds: int,
    now: int | None = None,
) -> str:
    issued_at = int(now if now is not None else time.time())
    body: dict[str, Any] = {
        "sub": subject_id,
        "scopes": sorted(scopes),
        "iat": issued_at,
        "exp": issued_at + ttl_seconds,
    }
    encoded_body = _b64_encode(json.dumps(body, separators=(",", ":")).encode("utf-8"))
    signature = hmac.new(secret.encode("utf-8"), encoded_body.encode("ascii"), hashlib.sha256)
    return f"{encoded_body}.{_b64_encode(signature.digest())}"


def authenticate_local_token(token: str | None, *, secret: str, now: int | None = None) -> Subject:
    if not token:
        raise AuthError("missing_token")
    try:
        encoded_body, encoded_signature = token.split(".", 1)
    except ValueError as exc:
        raise AuthError("malformed_token") from exc

    expected = hmac.new(secret.encode("utf-8"), encoded_body.encode("ascii"), hashlib.sha256)
    if not hmac.compare_digest(_b64_encode(expected.digest()), encoded_signature):
        raise AuthError("invalid_signature")

    try:
        body = json.loads(_b64_decode(encoded_body))
    except (json.JSONDecodeError, ValueError) as exc:
        raise AuthError("invalid_payload") from exc

    current_time = int(now if now is not None else time.time())
    if int(body["exp"]) < current_time:
        raise AuthError("expired_token")

    return Subject(
        subject_id=str(body["sub"]),
        scopes=frozenset(str(scope) for scope in body["scopes"]),
    )
