"""Email sending (stdlib smtplib). Falls back to console logging when
SMTP is not configured, so the OTP flow stays testable offline."""

import logging
import smtplib
from email.message import EmailMessage

from app.core.config import settings

logger = logging.getLogger(__name__)


def is_configured() -> bool:
    return bool(settings.SMTP_HOST and settings.SMTP_USER and settings.SMTP_PASSWORD)


def send_otp_email(to_email: str, otp: str) -> bool:
    """Return True if actually emailed, False if only console-logged."""
    if not is_configured():
        logger.warning("SMTP not configured; OTP for %s: %s", to_email, otp)
        print(f"[DEV] OTP for {to_email}: {otp}")
        return False
    msg = EmailMessage()
    msg["Subject"] = "Your password reset code"
    msg["From"] = settings.SMTP_FROM or settings.SMTP_USER
    msg["To"] = to_email
    msg.set_content(
        f"Your password reset code is: {otp}\n\n"
        "It expires in 10 minutes. If you did not request this, ignore this email."
    )
    with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT, timeout=15) as s:
        s.starttls()
        s.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
        s.send_message(msg)
    return True
