# ruff: noqa: B008

import base64
import hashlib
import hmac
import json
import os
import secrets
import time
from dataclasses import dataclass
from uuid import UUID

from fastapi import Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.errors import ApiProblem
from app.db.session import get_session
from app.models import Merchant

SESSION_COOKIE_NAME = "mi_session"
SESSION_TTL_SECONDS = 30 * 60
CSRF_HEADER_NAME = "X-CSRF-Token"


@dataclass(frozen=True)
class MerchantSession:
    merchant_id: UUID
    expires_at: int
    csrf_token: str


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def session_signing_key() -> bytes:
    value = os.getenv("MI_SESSION_SIGNING_SECRET", "")
    key = value.encode("utf-8")
    if len(key) < 32:
        raise ApiProblem(
            503,
            "DEPENDENCY_UNAVAILABLE",
            "Demo sessions are not configured.",
            retryable=False,
        )
    return key


def allowed_origins() -> set[str]:
    configured = os.getenv("MI_ALLOWED_ORIGINS", "")
    origins = {origin.strip().rstrip("/") for origin in configured.split(",") if origin.strip()}
    if not origins and os.getenv("APP_ENV", "development").lower() == "development":
        origins = {"http://localhost:5173", "http://127.0.0.1:5173"}
    return origins


def validate_browser_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if origin is None:
        return
    if origin.rstrip("/") not in allowed_origins():
        raise ApiProblem(403, "FORBIDDEN", "This origin is not allowed.")


def cookie_secure() -> bool:
    configured = os.getenv("MI_COOKIE_SECURE")
    app_env = os.getenv("APP_ENV", "development").lower()
    if configured is None:
        return app_env != "development"
    value = configured.lower()
    if value not in {"true", "false"}:
        raise ApiProblem(503, "DEPENDENCY_UNAVAILABLE", "Cookie security is misconfigured.")
    if value == "false" and app_env != "development":
        raise ApiProblem(
            503, "DEPENDENCY_UNAVAILABLE", "Secure cookies are required outside development."
        )
    return value == "true"


def create_session_token(
    merchant_id: UUID, *, now: int | None = None
) -> tuple[str, MerchantSession]:
    expires_at = (now if now is not None else int(time.time())) + SESSION_TTL_SECONDS
    csrf_token = _b64encode(secrets.token_bytes(32))
    payload = _b64encode(
        json.dumps(
            {"merchant_id": str(merchant_id), "expires_at": expires_at, "csrf_token": csrf_token},
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    )
    signature = _b64encode(
        hmac.new(session_signing_key(), payload.encode("ascii"), hashlib.sha256).digest()
    )
    return f"{payload}.{signature}", MerchantSession(merchant_id, expires_at, csrf_token)


def read_session_token(value: str | None, *, now: int | None = None) -> MerchantSession:
    if not value or "." not in value:
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.")
    payload, supplied_signature = value.split(".", 1)
    try:
        expected_signature = _b64encode(
            hmac.new(session_signing_key(), payload.encode("ascii"), hashlib.sha256).digest()
        )
    except (UnicodeEncodeError, ValueError) as exc:
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.") from exc
    if not hmac.compare_digest(supplied_signature, expected_signature):
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.")
    try:
        claims = json.loads(_b64decode(payload))
        merchant_id = UUID(claims["merchant_id"])
        expires_at = int(claims["expires_at"])
        csrf_token = str(claims["csrf_token"])
    except (ValueError, TypeError, KeyError, json.JSONDecodeError) as exc:
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.") from exc
    if expires_at <= (now if now is not None else int(time.time())):
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.")
    if len(csrf_token) < 32:
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.")
    return MerchantSession(merchant_id, expires_at, csrf_token)


def get_merchant_session(request: Request) -> MerchantSession:
    return read_session_token(request.cookies.get(SESSION_COOKIE_NAME))


def require_csrf(request: Request, merchant_session: MerchantSession) -> None:
    supplied = request.headers.get(CSRF_HEADER_NAME, "")
    if not hmac.compare_digest(supplied, merchant_session.csrf_token):
        raise ApiProblem(403, "FORBIDDEN", "A valid CSRF token is required.")


def get_current_merchant(
    request: Request,
    session: Session = Depends(get_session),
) -> Merchant:
    merchant_session = get_merchant_session(request)
    merchant = session.scalar(select(Merchant).where(Merchant.id == merchant_session.merchant_id))
    if merchant is None:
        raise ApiProblem(401, "UNAUTHENTICATED", "A valid demo session is required.")
    return merchant
