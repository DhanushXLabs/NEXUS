"""Module 9 (part): answer grading + understanding score.

Short answers are graded semantically by the AI provider when a key is
configured, otherwise by deterministic keyword overlap (works offline).
"""

from app.services import ai_provider
from app.services.text_analyzer import WORD_RE


def grade_short(expected_keywords: list[str], user_answer: str) -> tuple[float, str]:
    if not user_answer or len(WORD_RE.findall(user_answer)) < 3:
        return 0.0, "Answer too short to evaluate."
    if not expected_keywords:
        return (0.5, "No reference points; partial credit.") if user_answer.strip() else (0.0, "Empty answer.")
    given = set(WORD_RE.findall(user_answer.lower()))
    expected = {w.lower() for w in expected_keywords}
    hit = len(given & expected)
    score = round(min(1.0, hit / max(1, len(expected)) * 1.4), 2)
    return score, f"Covered {hit} of {len(expected)} key points."


def ai_grade_shorts(items: list[dict]) -> dict[str, dict] | None:
    """Batch-grade short answers with AI. Returns {qid: {score, feedback}} or None."""
    if not ai_provider.is_configured() or not items:
        return None
    try:
        import json

        payload = [
            {"question_id": it["question_id"], "question": it["question"],
             "reference_points": ", ".join(it.get("expected_keywords", [])[:8]),
             "student_answer": it["user_answer"]}
            for it in items
        ]
        system = (
            "Grade student answers against the reference points. Respond with "
            "a JSON object: {\"grades\": {\"<question_id>\": {\"score\": 0.0-1.0, "
            "\"feedback\": \"one sentence\"}}}. Be fair to paraphrases."
        )
        raw = ai_provider.complete(system, json.dumps(payload)[:6000],
                                   max_tokens=1500, json_mode=True)
        grades = json.loads(raw).get("grades", {})
        return {
            qid: {"score": round(max(0.0, min(1.0, float(g.get("score", 0)))), 2),
                  "feedback": str(g.get("feedback", ""))[:300]}
            for qid, g in grades.items() if isinstance(g, dict)
        }
    except Exception:
        return None


def _norm_bool(answer: str) -> bool | None:
    t = answer.strip().lower()
    if t in ("true", "t", "yes", "y", "1"):
        return True
    if t in ("false", "f", "no", "n", "0"):
        return False
    return None


def grade_attempt(questions: list[dict], answers: dict[str, str],
                  ai_grades: dict[str, dict] | None = None) -> dict:
    ai_grades = ai_grades or {}
    results: list[dict] = []
    topics: dict[str, list[float]] = {}

    for q in questions:
        qid = q["question_id"]
        user = (answers.get(qid, "") or "").strip()
        qtype = q["type"]
        if qtype == "mcq":
            options = q.get("options", [])
            correct_idx = q.get("correct_index", 0)
            correct_text = options[correct_idx] if options else ""
            ok = user == str(correct_idx) or user.lower() == correct_text.lower()
            score = 1.0 if ok else 0.0
            feedback = "Correct." if ok else f"Correct answer: {correct_text}."
        elif qtype == "true_false":
            want = bool(q.get("correct_bool"))
            got = _norm_bool(user)
            ok = got is not None and got == want
            score = 1.0 if ok else 0.0
            correct_text = "True" if want else "False"
            feedback = "Correct." if ok else f"Correct answer: {correct_text}."
        else:  # short
            correct_text = q.get("explanation", "")
            if qid in ai_grades:
                score = ai_grades[qid]["score"]
                feedback = ai_grades[qid]["feedback"] or "Graded by AI."
            else:
                score, feedback = grade_short(q.get("expected_keywords", []), user)
        results.append({
            "question_id": qid, "score": score, "user_answer": user,
            "correct_answer": correct_text,
            "explanation": q.get("explanation", ""), "feedback": feedback,
            "topic": q.get("topic", "General"),
        })
        topics.setdefault(q.get("topic", "General"), []).append(score)

    total = round(sum(r["score"] for r in results) / max(1, len(results)) * 100, 1)
    topic_scores = {t: round(sum(v) / len(v) * 100, 1) for t, v in topics.items()}
    mistakes = [
        f"{r['question_id']}: {r['correct_answer']}" for r in results if r["score"] < 0.5
    ]
    recommendations = [
        f"Revise '{t}' and retry." for t, s in topic_scores.items() if s < 60
    ]
    if total >= 80:
        recommendations.append("Strong understanding demonstrated.")
    elif total < 40:
        recommendations.append("Re-read the material and attempt the test again.")
    if not recommendations:
        recommendations.append("Good progress; review the missed questions.")

    return {
        "score": total, "results": results, "topic_scores": topic_scores,
        "mistakes": mistakes, "recommendations": recommendations,
    }
