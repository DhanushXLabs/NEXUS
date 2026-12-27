"""Module 9: Knowledge Verification System.

Generates questions/coding challenges from analyzed material, evaluates
answers, and produces an understanding score. AI-assisted when a key is
configured, deterministic rule-based otherwise.
"""

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.schemas import (
    AttemptSummary,
    VerifyAttemptResponse,
    VerifyGenerateRequest,
    VerifySubmitRequest,
    VerifyTestResponse,
)
from app.services import ai_provider
from app.services.ai_verify import ai_generate
from app.services.audit import log_action
from app.services.grader import ai_grade_shorts, grade_attempt
from app.services.question_gen import (
    generate_code_questions,
    generate_text_questions,
)

router = APIRouter(prefix="/api/verify", tags=["Verify"])


def _public(questions: list[dict]) -> list[dict]:
    return [
        {
            "question_id": q["question_id"],
            "type": q["type"],
            "question": q["question"],
            "options": q.get("options"),
            "topic": q.get("topic", "General"),
        }
        for q in questions
    ]


@router.post("/generate", response_model=VerifyTestResponse)
def generate_test(
    payload: VerifyGenerateRequest,
    current_user=Depends(get_current_user),
):
    db = get_db()
    try:
        oid = ObjectId(payload.analysis_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid analysis_id",
        )
    analysis = db.analyses.find_one({"_id": oid, "user_id": current_user["_id"]})
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found"
        )

    kind = analysis["input_type"]
    content = analysis["original_content"]
    language = analysis.get("language")
    before = db.analysis_results.find_one({"analysis_id": analysis["_id"]}) or {}
    metrics = before.get("metrics", {})
    issues = before.get("issues", [])
    full_metrics = {**metrics, "issues": issues}

    questions = ai_generate(content, kind, language, payload.num_questions)
    method = ai_provider.provider_name() if questions else "rule-based"
    if not questions:
        seed = payload.analysis_id
        if kind == "code":
            questions = generate_code_questions(
                content, language or "python", full_metrics,
                payload.num_questions, seed,
            )
        else:
            questions = generate_text_questions(
                content, metrics.get("keywords", []),
                payload.num_questions, seed,
            )
    if not questions:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not generate questions from this material.",
        )

    now = datetime.now(timezone.utc)
    test_id = db.verification_tests.insert_one({
        "analysis_id": analysis["_id"],
        "user_id": current_user["_id"],
        "input_type": kind,
        "questions": questions,
        "method": method,
        "difficulty": "mixed",
        "created_at": now,
    }).inserted_id
    log_action(db, current_user["_id"], "verification_generated", {
        "analysis_id": payload.analysis_id, "test_id": str(test_id),
    })

    return {
        "test_id": str(test_id),
        "analysis_id": payload.analysis_id,
        "input_type": kind,
        "method": method,
        "questions": _public(questions),
        "created_at": now,
    }


@router.post("/submit", response_model=VerifyAttemptResponse)
def submit_attempt(
    payload: VerifySubmitRequest,
    current_user=Depends(get_current_user),
):
    db = get_db()
    try:
        oid = ObjectId(payload.test_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid test_id",
        )
    test = db.verification_tests.find_one(
        {"_id": oid, "user_id": current_user["_id"]}
    )
    if not test:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Test not found"
        )

    questions = test["questions"]
    answers = {a.question_id: a.answer for a in payload.answers}

    shorts = [
        {"question_id": q["question_id"], "question": q["question"],
         "expected_keywords": q.get("expected_keywords", []),
         "user_answer": answers.get(q["question_id"], "")}
        for q in questions if q["type"] == "short"
    ]
    graded = grade_attempt(questions, answers, ai_grade_shorts(shorts))

    now = datetime.now(timezone.utc)
    attempt_id = db.verification_attempts.insert_one({
        "test_id": test["_id"],
        "user_id": current_user["_id"],
        "analysis_id": test["analysis_id"],
        "answers": [{"question_id": q["question_id"],
                     "answer": answers.get(q["question_id"], "")}
                    for q in questions],
        "score": graded["score"],
        "topic_scores": graded["topic_scores"],
        "feedback": graded["recommendations"],
        "results": graded["results"],
        "completed_at": now,
    }).inserted_id
    log_action(db, current_user["_id"], "verification_submitted", {
        "test_id": payload.test_id, "score": graded["score"],
    })

    return {
        "attempt_id": str(attempt_id),
        "test_id": payload.test_id,
        **graded,
        "completed_at": now,
    }


@router.get("/attempts", response_model=list[AttemptSummary])
def list_attempts(current_user=Depends(get_current_user)):
    db = get_db()
    docs = db.verification_attempts.find(
        {"user_id": current_user["_id"]}, {"score": 1, "test_id": 1, "completed_at": 1}
    ).sort("completed_at", -1).limit(50)
    return [
        {
            "attempt_id": str(d["_id"]),
            "test_id": str(d["test_id"]),
            "score": d.get("score", 0),
            "completed_at": d.get("completed_at"),
        }
        for d in docs
    ]