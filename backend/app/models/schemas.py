from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


# ---------- Auth ----------
class UserRegister(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return v.strip()


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class UserPublic(BaseModel):
    id: str
    name: str
    email: str
    role: str
    status: str
    created_at: datetime | None = None
    last_login: datetime | None = None

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserPublic


class MessageResponse(BaseModel):
    message: str
    detail: Any | None = None


class ForgotPasswordResponse(MessageResponse):
    # Present only when email delivery is unavailable, so the flow still works
    # for local/demo deployments without SMTP configured.
    otp: str | None = None
    delivery: str | None = None


# ---------- Forgot password (OTP) ----------
class ForgotRequest(BaseModel):
    email: EmailStr


class VerifyOtpRequest(BaseModel):
    email: EmailStr
    otp: str = Field(min_length=4, max_length=12)


class ResetTokenResponse(BaseModel):
    reset_token: str
    expires_in: int
    message: str


class ResetPasswordRequest(BaseModel):
    reset_token: str = Field(min_length=1)
    new_password: str = Field(min_length=8, max_length=128)


class ChangePasswordRequest(BaseModel):
    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=8, max_length=128)


class UpdateProfileRequest(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    email: EmailStr

    @field_validator("name")
    @classmethod
    def clean_name(cls, v: str) -> str:
        return v.strip()


class ActivityItem(BaseModel):
    id: str
    action: str
    timestamp: datetime | None = None
    details: dict[str, Any] = Field(default_factory=dict)


class ActivityList(BaseModel):
    items: list[ActivityItem]
    total: int
    page: int
    page_size: int


# ---------- Analysis (used from Milestone 2 onward) ----------
class TextAnalysisRequest(BaseModel):
    content: str = Field(min_length=1)
    title: str | None = None


class CodeAnalysisRequest(BaseModel):
    code: str = Field(min_length=1)
    language: Literal[
        "python", "java", "c", "cpp", "javascript", "html", "css", "sql"
    ] = "python"
    title: str | None = None


class DetectRequest(BaseModel):
    content: str = Field(min_length=1)


# ---------- History & reports (Module 10) ----------
class HistoryItem(BaseModel):
    analysis_id: str
    input_type: str
    file_name: str | None = None
    language: str | None = None
    title: str | None = None
    quality_score: float | None = None
    ai_likelihood: int | None = None
    created_at: datetime | None = None


class HistoryList(BaseModel):
    items: list[HistoryItem] = []
    total: int = 0
    page: int = 1
    page_size: int = 20


class DashboardSummary(BaseModel):
    total_analyses: int = 0
    rewrites_done: int = 0
    bugs_found: int = 0
    verification_tests: int = 0
    recent: list[HistoryItem] = []


class AnalysisDetail(BaseModel):
    analysis_id: str
    input_type: str
    file_name: str | None = None
    language: str | None = None
    title: str | None = None
    original_content: str = ""
    created_at: datetime | None = None
    result: dict[str, Any] = {}
    transformation: dict[str, Any] | None = None
    verification: list[dict[str, Any]] = []


class ReportResponse(BaseModel):
    generated_at: datetime | None = None
    summary: dict[str, Any] = {}
    detail: AnalysisDetail


# ---------- Admin (Module 11) ----------
class AdminUserItem(BaseModel):
    id: str
    name: str
    email: str
    role: str
    status: str
    analyses_count: int = 0
    created_at: datetime | None = None
    last_login: datetime | None = None


class StatusUpdate(BaseModel):
    status: Literal["active", "blocked"]


class AuditItem(BaseModel):
    id: str
    user_id: str
    user_email: str | None = None
    action: str
    timestamp: datetime | None = None
    activity_details: dict[str, Any] = {}


class AdminStats(BaseModel):
    total_users: int = 0
    active_users: int = 0
    blocked_users: int = 0
    total_logins: int = 0
    total_analyses: int = 0
    text_analyses: int = 0
    code_analyses: int = 0
    total_transformations: int = 0
    total_verification_tests: int = 0
    total_attempts: int = 0
    avg_understanding_score: float | None = None
    analyses_per_day: list[dict[str, Any]] = []
    recent_activity: list[AuditItem] = []
class VerifyGenerateRequest(BaseModel):
    analysis_id: str = Field(min_length=1)
    num_questions: int = Field(default=5, ge=3, le=10)


class QuestionPublic(BaseModel):
    question_id: str
    type: str
    question: str
    options: list[str] | None = None
    topic: str = "General"


class VerifyTestResponse(BaseModel):
    test_id: str
    analysis_id: str
    input_type: str
    method: str
    questions: list[QuestionPublic]
    created_at: datetime | None = None


class AnswerItem(BaseModel):
    question_id: str
    answer: str = ""


class VerifySubmitRequest(BaseModel):
    test_id: str = Field(min_length=1)
    answers: list[AnswerItem] = []


class PerQuestionResult(BaseModel):
    question_id: str
    score: float
    user_answer: str
    correct_answer: str
    explanation: str = ""
    feedback: str = ""
    topic: str = "General"


class VerifyAttemptResponse(BaseModel):
    attempt_id: str
    test_id: str
    score: float
    topic_scores: dict[str, float] = {}
    results: list[PerQuestionResult] = []
    mistakes: list[str] = []
    recommendations: list[str] = []
    completed_at: datetime | None = None


class AttemptSummary(BaseModel):
    attempt_id: str
    test_id: str
    score: float
    completed_at: datetime | None = None


# ---------- Transformation (Modules 5-8) ----------
class TransformRequest(BaseModel):
    analysis_id: str = Field(min_length=1)


class TransformResponse(BaseModel):
    analysis_id: str
    transformation_id: str
    transformation_type: str
    method: str
    original_content: str
    transformed_content: str
    changes_or_fixes: list[str] = []
    explanation: str | None = None
    suggestions: list[str] = []
    before_scores: dict[str, Any] = {}
    after_scores: dict[str, Any] = {}
    comparison: dict[str, Any] = {}
    created_at: datetime | None = None


# ---------- Analysis results (Modules 2-4) ----------
class AnalysisResponse(BaseModel):
    analysis_id: str
    input_type: str
    file_name: str | None = None
    language: str | None = None
    title: str | None = None
    quality_score: float
    ai_likelihood: int
    readability_score: float | None = None
    complexity: Any | None = None
    metrics: dict[str, Any] = {}
    issues: list[str] = []
    recommendations: list[str] = []
    created_at: datetime | None = None
