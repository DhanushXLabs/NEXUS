"""Module 11: Administrator Dashboard (stats, users, audit logs)."""

from datetime import datetime, timedelta, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.deps import require_admin
from app.db.database import get_db
from app.models.schemas import (
    AdminStats,
    AdminUserItem,
    AuditItem,
    StatusUpdate,
)
from app.services.audit import log_action

router = APIRouter(prefix="/api/admin", tags=["Admin"])

PAGE_SIZE_MAX = 100


@router.get("/stats", response_model=AdminStats)
def get_stats(admin=Depends(require_admin)):
    db = get_db()
    now = datetime.now(timezone.utc)
    week_ago = now - timedelta(days=7)

    total_users = db.users.count_documents({})
    active_users = db.users.count_documents({"status": "active"})
    blocked_users = db.users.count_documents({"status": "blocked"})
    total_logins = db.audit_logs.count_documents({"action": "login"})

    total_analyses = db.analyses.count_documents({})
    text_analyses = db.analyses.count_documents({"input_type": "text"})
    code_analyses = db.analyses.count_documents({"input_type": "code"})
    total_transformations = db.rewritten_contents.count_documents({})
    total_tests = db.verification_tests.count_documents({})
    total_attempts = db.verification_attempts.count_documents({})

    avg_score = None
    pipe = [{"$group": {"_id": None, "avg": {"$avg": "$score"}}}]
    agg = list(db.verification_attempts.aggregate(pipe))
    if agg and agg[0].get("avg") is not None:
        avg_score = round(agg[0]["avg"], 1)

    per_day = list(db.analyses.aggregate([
        {"$match": {"created_at": {"$gte": week_ago}}},
        {"$group": {"_id": {"$dateToString": {"format": "%Y-%m-%d",
                                              "date": "$created_at"}},
                    "count": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]))
    analyses_per_day = [{"date": d["_id"], "count": d["count"]} for d in per_day]

    recent = list(db.audit_logs.find().sort("timestamp", -1).limit(10))
    recent_activity = [_audit_item(db, r) for r in recent]

    return {
        "total_users": total_users,
        "active_users": active_users,
        "blocked_users": blocked_users,
        "total_logins": total_logins,
        "total_analyses": total_analyses,
        "text_analyses": text_analyses,
        "code_analyses": code_analyses,
        "total_transformations": total_transformations,
        "total_verification_tests": total_tests,
        "total_attempts": total_attempts,
        "avg_understanding_score": avg_score,
        "analyses_per_day": analyses_per_day,
        "recent_activity": recent_activity,
    }


def _audit_item(db, doc) -> dict:
    email = None
    try:
        user = db.users.find_one({"_id": doc.get("user_id")}, {"email": 1})
        email = user.get("email") if user else None
    except Exception:
        pass
    return {
        "id": str(doc["_id"]),
        "user_id": str(doc.get("user_id")),
        "user_email": email,
        "action": doc.get("action"),
        "timestamp": doc.get("timestamp"),
        "activity_details": doc.get("activity_details", {}),
    }


@router.get("/users", response_model=list[AdminUserItem])
def list_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=PAGE_SIZE_MAX),
    admin=Depends(require_admin),
):
    db = get_db()
    docs = db.users.find({}, {"password_hash": 0}).sort(
        "created_at", -1
    ).skip((page - 1) * page_size).limit(page_size)
    items = []
    for u in docs:
        items.append({
            "id": str(u["_id"]),
            "name": u.get("name"),
            "email": u.get("email"),
            "role": u.get("role"),
            "status": u.get("status"),
            "analyses_count": db.analyses.count_documents({"user_id": u["_id"]}),
            "created_at": u.get("created_at"),
            "last_login": u.get("last_login"),
        })
    return items


@router.patch("/users/{user_id}/status", response_model=AdminUserItem)
def set_user_status(
    user_id: str, payload: StatusUpdate, admin=Depends(require_admin)
):
    db = get_db()
    try:
        oid = ObjectId(user_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="Invalid user_id"
        )
    if str(admin["_id"]) == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Administrators cannot change their own status",
        )
    user = db.users.find_one({"_id": oid})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    db.users.update_one({"_id": oid}, {"$set": {"status": payload.status}})
    log_action(db, admin["_id"], "user_status_changed",
               {"target_user": user_id, "status": payload.status})
    user["status"] = payload.status
    return {
        "id": str(user["_id"]),
        "name": user.get("name"),
        "email": user.get("email"),
        "role": user.get("role"),
        "status": user.get("status"),
        "analyses_count": db.analyses.count_documents({"user_id": oid}),
        "created_at": user.get("created_at"),
        "last_login": user.get("last_login"),
    }


@router.get("/audit-logs", response_model=list[AuditItem])
def list_audit_logs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=PAGE_SIZE_MAX),
    admin=Depends(require_admin),
):
    db = get_db()
    docs = db.audit_logs.find().sort("timestamp", -1).skip(
        (page - 1) * page_size
    ).limit(page_size)
    return [_audit_item(db, d) for d in docs]
