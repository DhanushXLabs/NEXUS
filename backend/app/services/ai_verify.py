"""Module 9 (part): AI-assisted question generation (used when key exists).

Falls back to None on any failure so the router can use rule-based
generation instead.
"""

import json

from app.services import ai_provider

ALLOWED_TYPES = {"mcq", "short", "true_false"}


def _normalize(raw_questions: list[dict], rng_start: int = 1) -> list[dict] | None:
    questions: list[dict] = []
    qnum = rng_start - 1
    for raw in raw_questions:
        if not isinstance(raw, dict):
            return None
        qtype = str(raw.get("type", "")).lower()
        if qtype not in ALLOWED_TYPES:
            return None
        qnum += 1
        base = {
            "question_id": f"q{qnum}",
            "type": qtype,
            "question": str(raw.get("question", ""))[:500],
            "topic": str(raw.get("topic", "General"))[:80],
            "explanation": str(raw.get("explanation", ""))[:500],
            "expected_keywords": [str(k)[:40] for k in
                                  (raw.get("expected_keywords") or [])[:8]],
        }
        if not base["question"]:
            return None
        if qtype == "mcq":
            options = [str(o)[:200] for o in (raw.get("options") or [])[:5]]
            if len(options) < 2:
                return None
            if isinstance(raw.get("correct_index"), int) and \
                    0 <= raw["correct_index"] < len(options):
                correct_index = raw["correct_index"]
            else:
                correct_text = str(raw.get("correct_answer", "")).lower()
                matches = [i for i, o in enumerate(options)
                           if o.lower() == correct_text]
                if not matches:
                    return None
                correct_index = matches[0]
            base["options"] = options
            base["correct_index"] = correct_index
        elif qtype == "true_false":
            correct = raw.get("correct_answer", raw.get("correct_bool"))
            if isinstance(correct, bool):
                base["correct_bool"] = correct
            elif str(correct).lower() in ("true", "t", "yes", "1"):
                base["correct_bool"] = True
            elif str(correct).lower() in ("false", "f", "no", "0"):
                base["correct_bool"] = False
            else:
                return None
        questions.append(base)
    return questions or None


def ai_generate(content: str, kind: str, language: str | None,
                n: int) -> list[dict] | None:
    if not ai_provider.is_configured():
        return None
    try:
        if kind == "code":
            task = (
                f"Generate {n} verification questions for this {language} program: "
                "mix output prediction, code explanation, error finding and "
                "debugging tasks. "
            )
        else:
            task = (
                f"Generate {n} verification questions for this study material: "
                "mix multiple-choice (exactly 4 options), short-answer and "
                "true/false questions. "
            )
        system = (
            "You create understanding-check questions. Respond with a JSON "
            "object: {\"questions\": [{\"type\": \"mcq|short|true_false\", "
            "\"question\": \"...\", \"options\": [...4 for mcq...], "
            "\"correct_answer\": \"exact option text for mcq, true/false for "
            "true_false\", \"topic\": \"...\", \"explanation\": \"...\", "
            "\"expected_keywords\": [\"...for short...\"]}]}. JSON only."
        )
        raw = ai_provider.complete(
            system, task + "\n\nMaterial:\n" + content[:5000],
            max_tokens=2500, json_mode=True,
        )
        data = json.loads(raw).get("questions", [])
        return _normalize(data)
    except Exception:
        return None
