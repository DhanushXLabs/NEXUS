"""Module 7: Code Transformer and Explainer.

Explains code and produces an improved version. Uses the AI provider when
a key is configured; otherwise builds an explanation from the deterministic
analysis and applies only safe automated fixes (works offline).
"""

import json
import re

from app.services import ai_provider


def _rule_based_transform(code: str, language: str, analysis: dict) -> dict:
    lines = code.splitlines()
    lines = [ln.rstrip() for ln in lines]  # safe: trailing whitespace only
    fixes = []
    if any(len(raw) != len(raw.rstrip()) for raw in code.splitlines()):
        fixes.append("Removed trailing whitespace.")
    while lines and not lines[-1].strip():
        lines.pop()
    lines.append("")

    if language == "python":
        stripped = [ln for ln in lines if ln.strip()]
        has_docstring = bool(
            stripped and (stripped[0].startswith('"""') or stripped[0].startswith("'''"))
        )
        if not has_docstring:
            lines = ['"""Module."""', ""] + lines
            fixes.append("Added a missing module docstring placeholder.")

    loc = analysis.get("loc_total", len(lines))
    funcs = analysis.get("functions", [])
    func_desc = (
        ", ".join(f"{f['name']} (complexity {f['complexity']})" for f in funcs)
        if funcs else "no functions"
    )
    explanation = (
        f"This {language} program has {loc} lines with {func_desc}. "
        f"Code quality is {analysis.get('quality_score')}/100. "
    )
    top_issues = (analysis.get("issues") or [])[:4]
    if top_issues:
        explanation += "Main issues: " + "; ".join(top_issues)
    else:
        explanation += "No major issues were detected."

    suggestions = list(analysis.get("recommendations") or [])
    if language == "python" and funcs:
        suggestions.append(
            "Run the AI transformer (add an OpenAI key) for automatic "
            "variable renaming and structural refactoring."
        )
    if not fixes:
        fixes.append("No safe automated fixes applied; see suggestions.")

    return {
        "transformed_code": "\n".join(lines),
        "explanation": explanation,
        "suggestions": suggestions,
        "method": "rule-based",
        "fixes": fixes,
    }


def _ai_transform(code: str, language: str, analysis: dict) -> dict:
    system = (
        "You are an expert at making AI-generated code indistinguishable from human-written code. "
        "Your ONLY goal is to rewrite it so AI detection tools classify it as human-written (<30% AI likelihood). "
        "Critical rules:\n"
        "- Preserve EXACT behavior and functionality - same logic, same outputs.\n"
        "- Rename variables/functions to more natural, human-like names (mix of short/long naturally).\n"
        "- Restructure slightly with different formatting/style a real developer would use.\n"
        "- Vary comments - remove robotic comments, add minimal natural ones only if appropriate.\n"
        "- Use different patterns where equivalent (e.g., different loop styles if natural).\n"
        "- Break up or combine code in ways humans naturally do.\n"
        "- Avoid perfect symmetry, generic templates, or over-commented structure.\n"
        "- Make it look hand-typed, not generated.\n"
        "Respond ONLY with valid JSON: {\"explanation\": \"...\", \"transformed_code\": \"...\", \"suggestions\": [...], \"fixes\": [...] }"
    )
    user = (
        f"Language: {language}\n"
        f"Current AI likelihood: {analysis.get('ai_likelihood')}%\n"
        f"Rewrite this code to be human-like with <30% AI likelihood:\n\n{code[:6000]}"
    )
    raw = ai_provider.complete(system, user, max_tokens=4000, json_mode=True, temperature=0.9)
    try:
        data = json.loads(raw)
    except Exception:
        # try to extract code block
        m = re.search(r"```(?:\w+)?\n(.*?)```", raw, re.DOTALL)
        if m:
            data = {"transformed_code": m.group(1), "explanation": "Humanized rewrite", "suggestions": [], "fixes": ["Rewrote for human-like style"]}
        else:
            data = {"transformed_code": code, "explanation": "", "suggestions": [], "fixes": ["No rewrite applied"]}
    return {
        "transformed_code": data.get("transformed_code", code),
        "explanation": data.get("explanation", ""),
        "suggestions": data.get("suggestions", []),
        "method": ai_provider.provider_name(),
        "fixes": data.get("fixes", ["Humanized code to reduce AI patterns."]),
    }


def transform_code(code: str, language: str, analysis: dict) -> dict:
    if not code or not code.strip():
        raise ValueError("Code is empty")
    if ai_provider.is_configured():
        try:
            return _ai_transform(code, language, analysis or {})
        except Exception:
            result = _rule_based_transform(code, language, analysis or {})
            result["fixes"].append("AI service failed; used rule-based fallback.")
            return result
    result = _rule_based_transform(code, language, analysis or {})
    result["fixes"] = ["Applied safe formatting/cleanup. Run with AI configured for human-like rewriting."]
    result["method"] = "rule-based"
    return result
