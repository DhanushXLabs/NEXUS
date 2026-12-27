"""Module 8 (part): before/after comparison of re-analyzed material."""

from app.core.config import settings


def _num(value) -> float | None:
    return float(value) if isinstance(value, (int, float)) else None


def compare_results(before: dict, after: dict) -> dict:
    deltas: dict[str, dict] = {}
    for key in ("quality_score", "readability_score", "structure_score",
                "ai_likelihood"):
        b, a = _num(before.get(key)), _num(after.get(key))
        if b is not None and a is not None:
            deltas[key] = {"before": b, "after": a, "change": round(a - b, 1)}

    b_rep = before.get("repetition_level")
    a_rep = after.get("repetition_level")
    repetition = {"before": b_rep, "after": a_rep, "improved": None}
    order = {"High": 3, "Medium": 2, "Low": 1}
    if b_rep in order and a_rep in order:
        repetition["improved"] = order[a_rep] < order[b_rep]

    after_ai = _num(after.get("ai_likelihood"))
    target_met = (
        after_ai is not None and after_ai <= settings.AI_LIKELIHOOD_TARGET
    )

    return {
        "score_deltas": deltas,
        "repetition": repetition,
        "ai_likelihood_target": settings.AI_LIKELIHOOD_TARGET,
        "target_met": target_met,
        "note": (
            "AI-likelihood is an analytical target, not a detector guarantee "
            "(synopsis section 16)."
        ),
    }
