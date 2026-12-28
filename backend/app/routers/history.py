"""Module 10: User History and Report Generation."""

from datetime import datetime, timezone
import re

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.schemas import (
    AnalysisDetail,
    DashboardSummary,
    HistoryList,
    ReportResponse,
)
from app.services.audit import log_action

router = APIRouter(prefix="/api/history", tags=["History"])

PAGE_SIZE_MAX = 100


def _oid(value: str, name: str = "id") -> ObjectId:
    try:
        return ObjectId(value)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid {name}",
        )


def _result_map(db, analysis_ids: list) -> dict:
    """Fetch all analysis result summaries for a set of analyses in one query."""
    if not analysis_ids:
        return {}
    docs = db.analysis_results.find(
        {"analysis_id": {"$in": analysis_ids}},
        {
            "analysis_id": 1,
            "quality_score": 1,
            "ai_likelihood": 1,
            "issues": 1,
        },
    )
    return {d["analysis_id"]: d for d in docs}


def _history_item(doc: dict, result: dict) -> dict:
    return {
        "analysis_id": str(doc["_id"]),
        "input_type": doc.get("input_type"),
        "file_name": doc.get("file_name"),
        "language": doc.get("language"),
        "title": doc.get("title"),
        "quality_score": result.get("quality_score"),
        "ai_likelihood": result.get("ai_likelihood"),
        "created_at": doc.get("created_at"),
    }


def _full_detail(db, analysis: dict) -> dict:
    result = db.analysis_results.find_one({"analysis_id": analysis["_id"]}) or {}
    trans = db.rewritten_contents.find_one(
        {"analysis_id": analysis["_id"]}, sort=[("created_at", -1)]
    )
    tests = list(
        db.verification_tests.find({"analysis_id": analysis["_id"]}).sort(
            "created_at", -1
        )
    )
    verification = []
    for t in tests:
        attempts = list(
            db.verification_attempts.find(
                {"test_id": t["_id"]},
                {"score": 1, "topic_scores": 1, "completed_at": 1},
            ).sort("completed_at", -1)
        )
        verification.append({
            "test_id": str(t["_id"]),
            "method": t.get("method"),
            "num_questions": len(t.get("questions", [])),
            "created_at": t.get("created_at"),
            "attempts": [
                {"score": a.get("score"), "topic_scores": a.get("topic_scores", {}),
                 "completed_at": a.get("completed_at")}
                for a in attempts
            ],
        })
    return {
        "analysis_id": str(analysis["_id"]),
        "input_type": analysis.get("input_type"),
        "file_name": analysis.get("file_name"),
        "language": analysis.get("language"),
        "title": analysis.get("title"),
        "original_content": analysis.get("original_content", ""),
        "created_at": analysis.get("created_at"),
        "result": {
            "quality_score": result.get("quality_score"),
            "ai_likelihood": result.get("ai_likelihood"),
            "readability_score": result.get("readability_score"),
            "complexity": result.get("complexity"),
            "metrics": result.get("metrics", {}),
            "issues": result.get("issues", []),
            "recommendations": result.get("recommendations", []),
        },
        "transformation": (
            {
                "transformation_id": str(trans["_id"]),
                "transformation_type": trans.get("transformation_type"),
                "method": trans.get("method"),
                "transformed_content": trans.get("rewritten_content", ""),
                "comparison": trans.get("comparison", {}),
                "extra": trans.get("extra", {}),
                "created_at": trans.get("created_at"),
            }
            if trans else None
        ),
        "verification": verification,
    }


@router.get("", response_model=HistoryList)
def list_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=PAGE_SIZE_MAX),
    q: str = Query("", max_length=200),
    current_user=Depends(get_current_user),
):
    db = get_db()
    filt = {"user_id": current_user["_id"]}
    q = q.strip()
    if q:
        pattern = re.escape(q)
        filt["$or"] = [
            {"title": {"$regex": pattern, "$options": "i"}},
            {"file_name": {"$regex": pattern, "$options": "i"}},
            {"input_type": {"$regex": pattern, "$options": "i"}},
            {"language": {"$regex": pattern, "$options": "i"}},
        ]
    total = db.analyses.count_documents(filt)
    docs = list(
        db.analyses.find(filt).sort("created_at", -1).skip(
            (page - 1) * page_size
        ).limit(page_size)
    )
    results = _result_map(db, [d["_id"] for d in docs])
    items = [_history_item(d, results.get(d["_id"], {})) for d in docs]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.get("/summary", response_model=DashboardSummary)
def history_summary(current_user=Depends(get_current_user)):
    db = get_db()
    docs = list(
        db.analyses.find({"user_id": current_user["_id"]}).sort("created_at", -1)
    )
    ids = [d["_id"] for d in docs]
    results = _result_map(db, ids)

    if ids:
        rewrites_done = db.rewritten_contents.count_documents(
            {"analysis_id": {"$in": ids}}
        )
        verification_tests = db.verification_tests.count_documents(
            {"analysis_id": {"$in": ids}}
        )
    else:
        rewrites_done = 0
        verification_tests = 0

    bugs_found = sum(
        len(results.get(oid, {}).get("issues") or []) for oid in ids
    )
    recent = [
        _history_item(d, results.get(d["_id"], {})) for d in docs[:4]
    ]
    return {
        "total_analyses": len(docs),
        "rewrites_done": rewrites_done,
        "bugs_found": bugs_found,
        "verification_tests": verification_tests,
        "recent": recent,
    }


@router.get("/{analysis_id}", response_model=AnalysisDetail)
def get_detail(analysis_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    doc = db.analyses.find_one(
        {"_id": _oid(analysis_id, "analysis_id"), "user_id": current_user["_id"]}
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found"
        )
    return _full_detail(db, doc)


@router.get("/{analysis_id}/report", response_model=ReportResponse)
def get_report(analysis_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    doc = db.analyses.find_one(
        {"_id": _oid(analysis_id, "analysis_id"), "user_id": current_user["_id"]}
    )
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found"
        )
    detail = _full_detail(db, doc)
    best = None
    attempts = 0
    for t in detail["verification"]:
        for a in t["attempts"]:
            attempts += 1
            if best is None or (a.get("score") or 0) > best:
                best = a.get("score")
    comp = (detail["transformation"] or {}).get("comparison", {})
    log_action(db, current_user["_id"], "report_viewed",
               {"analysis_id": analysis_id})
    return {
        "generated_at": datetime.now(timezone.utc),
        "summary": {
            "input_type": detail["input_type"],
            "quality_score": detail["result"].get("quality_score"),
            "ai_likelihood": detail["result"].get("ai_likelihood"),
            "transformed": detail["transformation"] is not None,
            "ai_delta": (comp.get("score_deltas", {}).get("ai_likelihood") or {}).get("change"),
            "verification_attempts": attempts,
            "best_understanding_score": best,
        },
        "detail": detail,
    }


@router.delete("/{analysis_id}")
def delete_analysis(analysis_id: str, current_user=Depends(get_current_user)):
    db = get_db()
    oid = _oid(analysis_id, "analysis_id")
    doc = db.analyses.find_one({"_id": oid, "user_id": current_user["_id"]})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found"
        )
    test_ids = [t["_id"] for t in db.verification_tests.find(
        {"analysis_id": oid}, {"_id": 1})]
    db.analyses.delete_one({"_id": oid})
    db.analysis_results.delete_many({"analysis_id": oid})
    db.rewritten_contents.delete_many({"analysis_id": oid})
    db.verification_tests.delete_many({"analysis_id": oid})
    or_clauses = [{"analysis_id": oid}]
    if test_ids:
        or_clauses.append({"test_id": {"$in": test_ids}})
    db.verification_attempts.delete_many({"$or": or_clauses})
    log_action(db, current_user["_id"], "analysis_deleted",
               {"analysis_id": analysis_id})
    return {"message": "Analysis and related records deleted"}
