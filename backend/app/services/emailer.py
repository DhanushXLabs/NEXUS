"""Email delivery for password-reset OTPs (stdlib smtplib).

SMTP settings are read from environment variables first. If those are not
configured (or delivery fails), the backend can also use an encrypted SMTP
configuration stored in MongoDB's ``app_settings`` collection. This lets a
deployment send real email without committing secret values to the repo.
"""

import base64
import hashlib
import hmac
import logging
import smtplib
from dataclasses import dataclass
from email.message import EmailMessage
from urllib.parse import unquote, urlsplit

import requests
from cryptography.fernet import Fernet, InvalidToken
from pymongo.errors import PyMongoError

from app.core.config import settings
from app.db.database import get_db

logger = logging.getLogger(__name__)

_SETTINGS_ID = "smtp"
_last_failure: dict[str, str] = {}
_last_config_error: str | None = None


def email_diagnostics() -> dict:
    """Non-secret status used to diagnose mail delivery on a deployment."""
    env_cfg = _env_config()
    db_cfg = _db_config()
    return {
        "environment_configured": env_cfg is not None,
        "database_configured": db_cfg is not None,
        "config_error": _last_config_error,
        "last_failure": dict(_last_failure),
    }


@dataclass(frozen=True)
class SMTPConfig:
    host: str
    port: int
    username: str
    password: str
    from_email: str
    source: str
    relay_url: str = ""


def _fernet_for(secret: str) -> Fernet:
    digest = hashlib.sha256(("nexus-smtp-config-v1:" + secret).encode("utf-8")).digest()
    return Fernet(base64.urlsafe_b64encode(digest))


def _project_secrets() -> dict[str, str]:
    """Secrets that local and deployed backends normally share.

    Encrypting with each lets a deployment decrypt the stored SMTP config even
    if, for example, its MongoDB connection string differs slightly.
    """
    parsed = urlsplit(settings.MONGODB_URI)
    candidates = {
        "mongo": unquote(parsed.password or settings.MONGODB_URI),
        "mongodb_uri": settings.MONGODB_URI,
        "gemini": settings.GEMINI_API_KEY,
        "openai": settings.OPENAI_API_KEY,
    }
    return {name: value for name, value in candidates.items() if value}


def encrypt_smtp_password(password: str) -> dict[str, str]:
    plaintext = password.encode("utf-8")
    return {
        name: _fernet_for(secret).encrypt(plaintext).decode("ascii")
        for name, secret in _project_secrets().items()
    }


def decrypt_smtp_password(token: str | dict[str, str]) -> str:
    if isinstance(token, str):
        token = {"mongodb_uri": token}
    secrets = _project_secrets()
    for name, encrypted in token.items():
        secret = secrets.get(name)
        if not secret or not isinstance(encrypted, str):
            continue
        try:
            return _fernet_for(secret).decrypt(encrypted.encode("ascii")).decode("utf-8")
        except InvalidToken:
            continue
    raise InvalidToken()


def _env_config() -> SMTPConfig | None:
    if not (settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD):
        return None
    return SMTPConfig(
        host=settings.SMTP_HOST,
        port=int(settings.SMTP_PORT or 587),
        username=settings.SMTP_USER,
        password=settings.SMTP_PASSWORD,
        from_email=settings.SMTP_FROM or settings.SMTP_USER,
        source="environment",
        relay_url=settings.SMTP_RELAY_URL.strip().rstrip("/"),
    )


def _db_config(db=None) -> SMTPConfig | None:
    global _last_config_error
    try:
        collection = (db if db is not None else get_db()).app_settings
        doc = collection.find_one({"_id": _SETTINGS_ID})
    except (PyMongoError, AttributeError) as exc:
        _last_config_error = f"database: {type(exc).__name__}"
        logger.warning("Could not read SMTP settings from database: %s", exc)
        return None
    if not doc:
        _last_config_error = "database: missing_document"
        return None
    try:
        host = (doc.get("host") or "").strip()
        username = (doc.get("username") or "").strip()
        encrypted = doc.get("password_enc") or ""
        if not (host and username and encrypted):
            _last_config_error = "database: incomplete_document"
            return None
        password = decrypt_smtp_password(encrypted)
        _last_config_error = None
        return SMTPConfig(
            host=host,
            port=int(doc.get("port") or 587),
            username=username,
            password=password,
            from_email=(doc.get("from_email") or username).strip(),
            source="database",
            relay_url=(doc.get("relay_url") or "").strip().rstrip("/"),
        )
    except (InvalidToken, ValueError, TypeError) as exc:
        _last_config_error = f"database: {type(exc).__name__}"
        logger.warning("Stored SMTP settings could not be decrypted: %s", exc)
        return None


def _candidate_configs(db=None) -> list[SMTPConfig]:
    configs: list[SMTPConfig] = []
    env_cfg = _env_config()
    if env_cfg:
        configs.append(env_cfg)
    db_cfg = _db_config(db)
    if db_cfg and not any(
        c.host == db_cfg.host
        and c.port == db_cfg.port
        and c.username == db_cfg.username
        and c.password == db_cfg.password
        and c.relay_url == db_cfg.relay_url
        for c in configs
    ):
        configs.append(db_cfg)
    return configs


def is_configured(db=None) -> bool:
    return bool(_candidate_configs(db))


def _send_with_config(config: SMTPConfig, to_email: str, otp: str) -> None:
    msg = EmailMessage()
    msg["Subject"] = "Your Nexus password reset code"
    msg["From"] = config.from_email
    msg["To"] = to_email
    msg.set_content(
        f"Your Nexus password reset code is: {otp}\n\n"
        "It expires in 10 minutes. If you did not request this, "
        "you can safely ignore this email."
    )
    if config.port == 465:
        with smtplib.SMTP_SSL(config.host, config.port, timeout=20) as server:
            server.login(config.username, config.password)
            server.send_message(msg)
        return
    with smtplib.SMTP(config.host, config.port, timeout=20) as server:
        server.ehlo()
        server.starttls()
        server.ehlo()
        server.login(config.username, config.password)
        server.send_message(msg)


def _relay_signature(config: SMTPConfig, to_email: str, otp: str) -> str:
    canonical = "\n".join([
        "v1",
        to_email,
        otp,
        config.host,
        str(config.port),
        config.username,
        config.from_email,
    ])
    return hmac.new(
        config.password.encode("utf-8"),
        canonical.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()


def _send_via_relay(config: SMTPConfig, to_email: str, otp: str) -> None:
    if not config.relay_url:
        raise RuntimeError("No email relay configured")
    payload = {
        "to": to_email,
        "otp": otp,
        "smtp": {
            "host": config.host,
            "port": config.port,
            "user": config.username,
            "pass": config.password,
            "from": config.from_email,
        },
        "sig": _relay_signature(config, to_email, otp),
    }
    response = requests.post(
        config.relay_url,
        json=payload,
        timeout=20,
        headers={"User-Agent": "Nexus-Backend/1.0"},
    )
    response.raise_for_status()
    if not response.json().get("ok"):
        raise RuntimeError("Email relay rejected the request")


def _record_failure(source: str, exc: Exception) -> None:
    _last_failure.clear()
    _last_failure.update(
        source=source,
        error_type=type(exc).__name__,
        error=str(exc)[:200],
    )
    logger.warning(
        "Email delivery failed via %s settings: %s: %s",
        source,
        type(exc).__name__,
        exc,
    )


def send_otp_email(to_email: str, otp: str, db=None) -> bool:
    """Return True only when the email was actually accepted for delivery."""
    configs = _candidate_configs(db)
    if not configs:
        logger.warning(
            "SMTP is not configured; cannot send password reset email to %s",
            to_email,
        )
        return False

    relay_configs = [config for config in configs if config.relay_url]
    # Prefer the HTTPS relay when configured, because free hosts may block SMTP.
    for config in relay_configs:
        try:
            _send_via_relay(config, to_email, otp)
            logger.info(
                "Password reset email sent to %s via HTTPS relay (%s config)",
                to_email,
                config.source,
            )
            return True
        except Exception as exc:
            _record_failure(f"{config.source}-relay", exc)
    for config in configs:
        try:
            _send_with_config(config, to_email, otp)
            logger.info(
                "Password reset email sent to %s via %s SMTP settings",
                to_email,
                config.source,
            )
            return True
        except Exception as exc:
            _record_failure(f"{config.source}-smtp", exc)
    return False
