"""Audit logging helper (synopsis section 10 + Module 11 feed)."""

from datetime import datetime, timezone


def log_action(db, user_id, action: str, details: dict | None = None) -> None:
    try:
        db.audit_logs.insert_one({
            "user_id": user_id,
            "action": action,
            "timestamp": datetime.now(timezone.utc),
            "activity_details": details or {},
        })
    except Exception:
        pass  # auditing must never break the request
