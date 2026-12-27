"""Modules 5-8: AI-assisted transformation + re-analysis + comparison."""

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, HTTPException, status

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.schemas import TransformRequest, TransformResponse
from app.services.audit import log_action
from app.services.code_analyzer import analyze_code
from app.services.code_transformer import transform_code
from app.services.comparison import compare_results
from app.services.rewriter import rewrite_text
from app.services.text_analyzer import analyze_text

router = APIRouter(prefix="/api/transform", tags=["Transform"])


def _load_user_analysis(db, analysis_id: str, user_id: ObjectId) -> dict:
    try:
        oid = ObjectId(analysis_id)
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Invalid analysis_id",
        )
    doc = db.analyses.find_one({"_id": oid, "user_id": user_id})
    if not doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found"
        )
    return doc


def _scores(result: dict) -> dict:
    return {
        k: result.get(k)
        for k in ("quality_score", "readability_score", "structure_score",
                  "ai_likelihood", "ai_verdict", "ai_confidence",
                  "repetition_level")
        if result.get(k) is not None
    }


def _store(db, analysis: dict, ttype: str, transformed: str, method: str,
           comparison: dict, extra: dict) -> str:
    now = datetime.now(timezone.utc)
    return str(db.rewritten_contents.insert_one({
        "analysis_id": analysis["_id"],
        "original_content": analysis["original_content"],
        "rewritten_content": transformed,
        "transformation_type": ttype,
        "method": method,
        "comparison": comparison,
        "extra": extra,
        "created_at": now,
    }).inserted_id)


@router.post("/text", response_model=TransformResponse)
def transform_text_endpoint(
    payload: TransformRequest,
    current_user=Depends(get_current_user),
):
    db = get_db()
    analysis = _load_user_analysis(db, payload.analysis_id, current_user["_id"])
    if analysis["input_type"] != "text":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This analysis is not text; use /api/transform/code.",
        )

    before = db.analysis_results.find_one({"analysis_id": analysis["_id"]}) or {}
    before_metrics = before.get("metrics", {})
    issues = before.get("issues", [])
    before_scores_data = {
        **before_metrics,
        "quality_score": before.get("quality_score", before_metrics.get("quality_score")),
        "ai_likelihood": before.get("ai_likelihood", before_metrics.get("ai_likelihood")),
        "readability_score": before.get("readability_score", before_metrics.get("readability_score")),
        "issues": issues,
    }

    result = rewrite_text(
        analysis["original_content"], issues
    )
    after = analyze_text(result["rewritten_content"])
    comparison = compare_results(before_scores_data, after)

    tid = _store(db, analysis, "knowledge_rewrite",
                 result["rewritten_content"], result["method"],
                 comparison, {"changes": result["changes"]})
    log_action(db, current_user["_id"], "text_transformation", {
        "analysis_id": payload.analysis_id, "method": result["method"],
    })

    return {
        "analysis_id": payload.analysis_id,
        "transformation_id": tid,
        "transformation_type": "knowledge_rewrite",
        "method": result["method"],
        "original_content": analysis["original_content"],
        "transformed_content": result["rewritten_content"],
        "changes_or_fixes": result["changes"],
        "explanation": None,
        "suggestions": after.get("recommendations", []),
        "before_scores": _scores(before_scores_data),
        "after_scores": _scores(after),
        "comparison": comparison,
        "created_at": datetime.now(timezone.utc),
    }


@router.post("/code", response_model=TransformResponse)
def transform_code_endpoint(
    payload: TransformRequest,
    current_user=Depends(get_current_user),
):
    db = get_db()
    analysis = _load_user_analysis(db, payload.analysis_id, current_user["_id"])
    if analysis["input_type"] != "code":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This analysis is not code; use /api/transform/text.",
        )

    language = analysis.get("language") or "python"
    before = db.analysis_results.find_one({"analysis_id": analysis["_id"]}) or {}
    before_metrics = before.get("metrics", {})
    issues = before.get("issues", [])
    recommendations = before.get("recommendations", [])
    before_analysis_data = {
        **before_metrics,
        "issues": issues,
        "recommendations": recommendations,
        "quality_score": before.get("quality_score", before_metrics.get("quality_score")),
        "ai_likelihood": before.get("ai_likelihood", before_metrics.get("ai_likelihood")),
        "readability_score": before.get("readability_score", before_metrics.get("readability_score")),
        "complexity": before.get("complexity", before_metrics.get("complexity")),
    }

    result = transform_code(
        analysis["original_content"], language, before_analysis_data
    )
    after = analyze_code(result["transformed_code"], language)
    comparison = compare_results(before_analysis_data, after)

    tid = _store(db, analysis, "code_transformation",
                 result["transformed_code"], result["method"],
                 comparison, {"suggestions": result["suggestions"]})
    log_action(db, current_user["_id"], "code_transformation", {
        "analysis_id": payload.analysis_id, "method": result["method"],
    })

    return {
        "analysis_id": payload.analysis_id,
        "transformation_id": tid,
        "transformation_type": "code_transformation",
        "method": result["method"],
        "original_content": analysis["original_content"],
        "transformed_content": result["transformed_code"],
        "changes_or_fixes": result.get("fixes", []),
        "explanation": result.get("explanation"),
        "suggestions": result.get("suggestions", []),
        "before_scores": _scores(before_analysis_data),
        "after_scores": _scores(after),
        "comparison": comparison,
        "created_at": datetime.now(timezone.utc),
    }
