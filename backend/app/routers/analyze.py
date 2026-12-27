"""Modules 2-4: input processing + text/code analysis endpoints."""

from datetime import datetime, timezone

from bson import ObjectId
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.core.deps import get_current_user
from app.db.database import get_db
from app.models.schemas import (
    AnalysisResponse,
    CodeAnalysisRequest,
    DetectRequest,
    TextAnalysisRequest,
)
from app.services.audit import log_action
from app.services.code_analyzer import analyze_code
from app.services.content_type import detect_content_type, validate_content_type
from app.services.extractors import (
    MAX_CHARS,
    EXT_TO_LANGUAGE,
    extract_text,
    validate_upload,
)
from app.services.text_analyzer import analyze_text

router = APIRouter(prefix="/api/analyze", tags=["Analyze"])


def _save_analysis(
    db,
    user_id: ObjectId,
    input_type: str,
    content: str,
    result: dict,
    file_name: str | None = None,
    language: str | None = None,
    title: str | None = None,
) -> dict:
    now = datetime.now(timezone.utc)
    analysis_id = db.analyses.insert_one({
        "user_id": user_id,
        "input_type": input_type,
        "file_name": file_name,
        "language": language,
        "title": title,
        "original_content": content[:MAX_CHARS],
        "created_at": now,
    }).inserted_id

    complexity = result.get("complexity")
    if isinstance(complexity, dict):
        complexity_value = complexity.get("label", str(complexity))
    else:
        complexity_value = complexity

    db.analysis_results.insert_one({
        "analysis_id": analysis_id,
        "quality_score": result.get("quality_score"),
        "ai_likelihood": result.get("ai_likelihood"),
        "readability_score": result.get("readability_score"),
        "complexity": complexity_value,
        "metrics": {k: v for k, v in result.items()
                    if k not in ("issues", "recommendations")},
        "issues": result.get("issues", []),
        "recommendations": result.get("recommendations", []),
    })

    log_action(db, user_id, f"{input_type}_analysis", {
        "analysis_id": str(analysis_id),
        "file_name": file_name,
        "language": language,
    })

    return {
        "analysis_id": str(analysis_id),
        "input_type": input_type,
        "file_name": file_name,
        "language": language,
        "title": title,
        "quality_score": result.get("quality_score", 0),
        "ai_likelihood": result.get("ai_likelihood", 0),
        "readability_score": result.get("readability_score"),
        "complexity": complexity,
        "metrics": {k: v for k, v in result.items()
                    if k not in ("issues", "recommendations")},
        "issues": result.get("issues", []),
        "recommendations": result.get("recommendations", []),
        "created_at": now,
    }


@router.post("/detect")
def detect_content(
    payload: DetectRequest,
    current_user=Depends(get_current_user),
):
    return detect_content_type(payload.content)


@router.post("/text", response_model=AnalysisResponse)
def analyze_text_endpoint(
    payload: TextAnalysisRequest,
    current_user=Depends(get_current_user),
):
    if len(payload.content) > MAX_CHARS:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Content too large. Limit is {MAX_CHARS} characters.",
        )
    try:
        validate_content_type(payload.content, "text")
        result = analyze_text(payload.content)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        )
    return _save_analysis(
        get_db(), current_user["_id"], "text", payload.content, result,
        title=payload.title,
    )


@router.post("/code", response_model=AnalysisResponse)
def analyze_code_endpoint(
    payload: CodeAnalysisRequest,
    current_user=Depends(get_current_user),
):
    if len(payload.code) > MAX_CHARS:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Code too large. Limit is {MAX_CHARS} characters.",
        )
    try:
        validate_content_type(payload.code, "code")
        result = analyze_code(payload.code, payload.language)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        )
    return _save_analysis(
        get_db(), current_user["_id"], "code", payload.code, result,
        language=payload.language, title=payload.title,
    )


@router.post("/upload", response_model=AnalysisResponse)
async def analyze_upload(
    file: UploadFile = File(...),
    language: str | None = Form(None),
    title: str | None = Form(None),
    current_user=Depends(get_current_user),
):
    data = await file.read()
    try:
        kind, detected = validate_upload(file.filename or "", len(data))
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)
        )

    ext = "." + (file.filename or "").rsplit(".", 1)[-1].lower()
    try:
        content = extract_text(data, ext)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        )
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Could not extract content from the uploaded file.",
        )

    try:
        validate_content_type(content, kind)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        )

    if kind == "code":
        lang = (language or detected or "python").lower()
        if lang not in EXT_TO_LANGUAGE.values():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported language '{lang}'.",
            )
        try:
            result = analyze_code(content, lang)
        except ValueError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
            )
        return _save_analysis(
            get_db(), current_user["_id"], "code", content, result,
            file_name=file.filename, language=lang, title=title,
        )

    try:
        result = analyze_text(content)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)
        )
    return _save_analysis(
        get_db(), current_user["_id"], "text", content, result,
        file_name=file.filename, title=title,
    )
