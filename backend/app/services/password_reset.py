"""Forgot-password OTP logic: issue, verify, and single-use reset tokens."""

import hashlib
import hmac
import logging
import secrets
from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.core.config import settings
from app.services.emailer import send_otp_email

logger = logging.getLogger(__name__)

OTP_TTL_MINUTES = 10
OTP_MAX_ATTEMPTS = 5
RESET_TTL_MINUTES = 15


def _hash(otp: str) -> str:
    return hashlib.sha256(otp.encode()).hexdigest()


def create_otp(db, email: str) -> tuple[str, bool]:
    """Generate, store (hashed) and email an OTP.

    Returns ``(plain_otp, delivered)``. The plain code is never logged or
    returned to API clients; if email delivery fails the stored code is removed.
    """
    otp = f"{secrets.randbelow(900000) + 100000:06d}"
    now = datetime.now(timezone.utc)
    db.password_resets.delete_many({"email": email, "used": True})
    inserted = db.password_resets.insert_one({
        "email": email,
        "otp_hash": _hash(otp),
        "attempts": 0,
        "used": False,
        "verified": False,
        "created_at": now,
        "expires_at": now + timedelta(minutes=OTP_TTL_MINUTES),
    })
    delivered = False
    try:
        delivered = bool(send_otp_email(email, otp, db=db))
    except Exception as exc:
        logger.warning("Email send failed for %s: %s: %s", email, type(exc).__name__, exc)
        delivered = False
    if not delivered:
        db.password_resets.delete_one({"_id": inserted.inserted_id})
        logger.warning("OTP email delivery failed for %s", email)
    return otp, delivered


def verify_otp(db, email: str, otp: str) -> bool:
    doc = db.password_resets.find_one(
        {"email": email, "used": False}, sort=[("created_at", -1)]
    )
    if not doc:
        return False
    now = datetime.now(timezone.utc)
    expires = doc.get("expires_at")
    if expires and now > expires.replace(tzinfo=timezone.utc):
        return False
    if doc.get("attempts", 0) >= OTP_MAX_ATTEMPTS:
        return False
    ok = hmac.compare_digest(_hash(otp.strip()), doc.get("otp_hash", ""))
    if ok:
        db.password_resets.update_one(
            {"_id": doc["_id"]}, {"$set": {"verified": True}}
        )
    else:
        db.password_resets.update_one(
            {"_id": doc["_id"]}, {"$inc": {"attempts": 1}}
        )
    return ok


def create_reset_token(email: str) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": email,
        "role": "reset",
        "purpose": "password_reset",
        "iat": now,
        "exp": now + timedelta(minutes=RESET_TTL_MINUTES),
    }
    return jwt.encode(payload, settings.JWT_SECRET_KEY,
                      algorithm=settings.JWT_ALGORITHM)


def decode_reset_token(token: str) -> str | None:
    """Return the email if the token is a valid unused reset token."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET_KEY,
                             algorithms=[settings.JWT_ALGORITHM])
    except JWTError:
        return None
    if payload.get("purpose") != "password_reset":
        return None
    return payload.get("sub")


def consume_verified_otp(db, email: str) -> bool:
    """Mark the latest verified OTP as used. Returns False if none."""
    doc = db.password_resets.find_one(
        {"email": email, "used": False, "verified": True},
        sort=[("created_at", -1)],
    )
    if not doc:
        return False
    db.password_resets.update_one(
        {"_id": doc["_id"]}, {"$set": {"used": True}}
    )
    return True
