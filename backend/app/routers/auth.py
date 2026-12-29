from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pymongo.errors import DuplicateKeyError, PyMongoError

from app.core.config import ROLE_USER, settings
from app.core.deps import get_current_user
from app.core.security import create_access_token, hash_password, verify_password
from app.db.database import get_db
from app.services.audit import log_action
from app.models.schemas import (
    ActivityList,
    ChangePasswordRequest,
    ForgotPasswordResponse,
    ForgotRequest,
    MessageResponse,
    ResetPasswordRequest,
    ResetTokenResponse,
    TokenResponse,
    UpdateProfileRequest,
    UserLogin,
    UserPublic,
    UserRegister,
    VerifyOtpRequest,
)
from app.services.password_reset import (
    consume_verified_otp,
    create_otp,
    create_reset_token,
    decode_reset_token,
    verify_otp,
)

router = APIRouter(prefix="/api/auth", tags=["Auth"])


def _to_public(user: dict) -> dict:
    return {
        "id": str(user["_id"]),
        "name": user["name"],
        "email": user["email"],
        "role": user["role"],
        "status": user["status"],
        "created_at": user.get("created_at"),
        "last_login": user.get("last_login"),
    }


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(payload: UserRegister):
    db = get_db()
    email = payload.email.lower().strip()

    if db.users.find_one({"email": email}):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )

    doc = {
        "name": payload.name,
        "email": email,
        "password_hash": hash_password(payload.password),
        "role": ROLE_USER,
        "status": "active",
        "created_at": datetime.now(timezone.utc),
        "last_login": datetime.now(timezone.utc),
    }

    try:
        result = db.users.insert_one(doc)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail="Email already registered"
        )
    except PyMongoError:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Database unavailable"
        )

    doc["_id"] = result.inserted_id

    # Only the developer account gets admin role.
    DEVELOPER_EMAIL = "dhanushmark3000@gmail.com"
    if email.strip().lower() == DEVELOPER_EMAIL:
        db.users.update_one({"_id": result.inserted_id}, {"$set": {"role": "admin"}})
        doc["role"] = "admin"

    token = create_access_token(str(result.inserted_id), doc["role"])
    log_action(db, result.inserted_id, "register", {"email": email})
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": _to_public(doc),
    }


@router.post("/login", response_model=TokenResponse)
def login(payload: UserLogin):
    db = get_db()
    email = payload.email.lower().strip()

    user = db.users.find_one({"email": email})
    if not user or not verify_password(payload.password, user.get("password_hash", "")):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password"
        )

    if user.get("status") == "blocked":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="Account is blocked"
        )

    now = datetime.now(timezone.utc)
    db.users.update_one({"_id": user["_id"]}, {"$set": {"last_login": now}})
    log_action(db, user["_id"], "login", {"email": email})

    token = create_access_token(str(user["_id"]), user["role"])
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "user": _to_public(user),
    }


@router.get("/me", response_model=UserPublic)
def me(current_user=Depends(get_current_user)):
    return _to_public(current_user)


@router.patch("/me", response_model=UserPublic)
def update_me(payload: UpdateProfileRequest, current_user=Depends(get_current_user)):
    db = get_db()
    email = payload.email.lower().strip()
    existing = db.users.find_one({"email": email})
    if existing and existing["_id"] != current_user["_id"]:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists",
        )
    db.users.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"name": payload.name, "email": email}},
    )
    updated = db.users.find_one({"_id": current_user["_id"]})
    log_action(db, current_user["_id"], "profile_updated", {"email": email})
    return _to_public(updated)


@router.get("/activity", response_model=ActivityList)
def my_activity(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    current_user=Depends(get_current_user),
):
    db = get_db()
    filt = {"user_id": current_user["_id"]}
    total = db.audit_logs.count_documents(filt)
    docs = (
        db.audit_logs.find(filt)
        .sort("timestamp", -1)
        .skip((page - 1) * page_size)
        .limit(page_size)
    )
    items = [
        {
            "id": str(d["_id"]),
            "action": d.get("action", ""),
            "timestamp": d.get("timestamp"),
            "details": d.get("activity_details", {}),
        }
        for d in docs
    ]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/change-password", response_model=MessageResponse)
def change_password(
    payload: ChangePasswordRequest,
    current_user=Depends(get_current_user),
):
    db = get_db()
    user = db.users.find_one({"_id": current_user["_id"]})
    if not user or not verify_password(
        payload.current_password, user.get("password_hash", "")
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Current password is incorrect",
        )
    if payload.current_password == payload.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="New password must be different from the current password",
        )
    db.users.update_one(
        {"_id": current_user["_id"]},
        {"$set": {"password_hash": hash_password(payload.new_password)}},
    )
    log_action(db, current_user["_id"], "password_changed")
    return {"message": "Password changed successfully"}


@router.post("/logout", response_model=MessageResponse)
def logout(current_user=Depends(get_current_user)):
    return {"message": "Logged out successfully"}


@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(payload: ForgotRequest):
    db = get_db()
    email = payload.email.lower().strip()
    if not db.users.find_one({"email": email}):
        # Generic response for unknown emails (no user enumeration).
        return {"message": "If an account exists for this email, a reset code was sent."}
    _, delivered = create_otp(db, email)
    if not delivered:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="We couldn't send the reset code right now. Please try again shortly.",
        )
    return {
        "message": "Reset code sent to your email. It expires in 10 minutes.",
        "delivery": "email",
    }


@router.post("/verify-otp", response_model=ResetTokenResponse)
def verify_otp_endpoint(payload: VerifyOtpRequest):
    from app.services.password_reset import RESET_TTL_MINUTES

    db = get_db()
    email = payload.email.lower().strip()
    if not verify_otp(db, email, payload.otp):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired code",
        )
    return {
        "reset_token": create_reset_token(email),
        "expires_in": RESET_TTL_MINUTES * 60,
        "message": "Code verified. Set your new password.",
    }


@router.post("/reset-password", response_model=MessageResponse)
def reset_password(payload: ResetPasswordRequest):
    db = get_db()
    email = decode_reset_token(payload.reset_token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired reset token",
        )
    if not consume_verified_otp(db, email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Reset session expired; request a new code",
        )
    user = db.users.find_one({"email": email})
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Account not found"
        )
    db.users.update_one(
        {"_id": user["_id"]},
        {"$set": {"password_hash": hash_password(payload.new_password)}},
    )
    log_action(db, user["_id"], "password_reset", {"email": email})
    return {"message": "Password reset successfully. Please log in."}
