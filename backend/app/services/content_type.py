"""Detect whether submitted content is source code or prose text.

Used to stop the Text Analysis module from scoring pasted code and the Code
Analysis module from scoring plain prose, and to auto-detect the language of
pasted code.
"""

import re

# Patterns that are essentially unambiguous source code on a single line.
STRONG_CODE_PATTERNS = (
    re.compile(r"^\s*(?:async\s+)?def\s+\w*\s*\("),                       # Python def
    re.compile(r"^\s*class\s+\w+[\s(:]"),                                 # Python/Java class
    re.compile(r"^\s*(?:from\s+[\w.]+\s+)?import\s+[\w.*{]+\s*(?:as\s+\w+)?\s*$"),
    re.compile(r"^\s*#include\s*[<\"].*[>\"]"),                          # C/C++
    re.compile(r"^\s*using\s+namespace\b"),                              # C++
    re.compile(r"^\s*(?:public|private|protected|static|final)\s+\w+\s+\w+"),
    re.compile(r"^\s*function\s+\w*\s*\("),                              # JS
    re.compile(r"\bfunction\s*\([^)]*\)\s*\{"),                          # JS anonymous
    re.compile(r"\b(?:const|let|var)\s+[A-Za-z_$][\w$]*\s*=\s*[^;]+\s*;"),
    re.compile(r"\b(?:print|printf|console\.log|System\.out\.println)\s*\("),
    re.compile(r"^\s*(?:for|while|if|with|try|except|else)\b.*(?::|\()"),
    re.compile(r"^\s*<!DOCTYPE\b|<\s*(?:html|head|body|div|span|script|style|table|form)\b", re.I),
    re.compile(r"^\s*(?:SELECT|INSERT\s+INTO|UPDATE|DELETE\s+FROM|CREATE\s+TABLE)\b.*(?:FROM|VALUES|SET|WHERE|;|\)|\bTABLE\b)", re.I),
    re.compile(r"^\s*@(?:media|import|keyframes)\b"),                    # CSS
    re.compile(r"^\s*(?:@media|[.#]?[A-Za-z_][\w-]*)\s*\{"),            # CSS rule block
)

CODE_START_RE = re.compile(
    r"^\s*(?:def|class|import|from|if|elif|else|for|while|return|try|except|finally|"
    r"with|async|await|pass|raise|assert|lambda|yield|public|private|protected|static|"
    r"void|int|float|double|char|bool|String|const|let|var|function|switch|case|"
    r"package|interface|struct|enum|namespace|using|SELECT|INSERT|UPDATE|DELETE|CREATE|"
    r"ALTER|DROP|<!DOCTYPE|@media)\b",
    re.I,
)

CODE_SYMBOLS = frozenset("{}[]()=;<>/*+-&|!?:@#$")
IDENTIFIER_RE = re.compile(r"\b[a-z][a-z0-9]*_[a-z0-9_]+\b|\b[a-z]+[A-Z][A-Za-z0-9]*\b")
CALL_RE = re.compile(r"\b[A-Za-z_$][\w$]*\(")
ASSIGN_RE = re.compile(r"(?<![=!<>])=(?!=)|\+=|-=|\*=|/=|==")
COMMENT_LINE_RE = re.compile(r"^\s*(?:#|//|/\*|\*|--)\s*")
PROSE_WORDS = frozenset(
    "the and is are was were to of in on for with that this from it as be by "
    "at or but not have has had they we you he she his her its their our "
    "students learn returns value about".split()
)
WORD_RE = re.compile(r"[A-Za-z]+")


def _has_strong_code_pattern(line: str) -> bool:
    return any(p.search(line) for p in STRONG_CODE_PATTERNS)


def _line_code_score(line: str) -> float:
    score = 0.0
    if _has_strong_code_pattern(line):
        score += 4
    if CODE_START_RE.match(line):
        score += 2
    if "{" in line and "}" in line:
        score += 2
    if ";" in line and not re.search(r"[.!?]\s*$", line):
        score += 1
    if ASSIGN_RE.search(line):
        score += 1
    if CALL_RE.search(line):
        score += 1
    if IDENTIFIER_RE.search(line):
        score += 1
    symbols = sum(1 for ch in line if ch in CODE_SYMBOLS)
    if symbols / max(len(line), 1) > 0.12:
        score += 1
    if line.rstrip().endswith(":") and not re.search(
        r"\b(?:e\.g|i\.e|note|warning|example|following)\b", line, re.I
    ):
        score += 0.5
    return score


def _line_prose_score(line: str) -> float:
    score = 0.0
    words = WORD_RE.findall(line)
    symbols = sum(1 for ch in line if ch in CODE_SYMBOLS)
    if re.search(r"[.!?]\s*$", line):
        score += 2
    if sum(1 for w in words if w.lower() in PROSE_WORDS) >= 3:
        score += 1.5
    if len(words) >= 3 and symbols / max(len(line), 1) < 0.05:
        score += 1
    return score


def detect_language(content: str) -> str | None:
    """Best-effort language guess for detected code (ordered by specificity)."""
    if re.search(r"^\s*#include\s*[<\"]|[^\n]*\bstd::|\busing namespace\b", content, re.M):
        return "cpp"
    if re.search(r"^\s*<!DOCTYPE\b|<\s*(?:html|head|body|div|script|table)\b", content, re.I | re.M):
        return "html"
    if re.search(
        r"^\s*@(?:media|import|keyframes)\b|^\s*[.#]?[A-Za-z_][\w-]*\s*\{",
        content, re.M,
    ) and re.search(r"\b(?:color|margin|padding|display|font|background)\s*:", content, re.I):
        return "css"
    if re.search(r"\b(?:SELECT\s+.+\s+FROM|INSERT\s+INTO|UPDATE\s+\w+\s+SET|CREATE\s+TABLE)\b", content, re.I):
        return "sql"
    if re.search(r"\b(?:public\s+(?:static\s+)?(?:class|void)|System\.out\.println|String\[\]\s*args)\b", content):
        return "java"
    if re.search(r"\b(?:const|let|var|function|=>|console\.log|document\.)\b", content):
        return "javascript"
    if re.search(r"^\s*(?:def|class|import|from)\b|\bprint\s*\(|\bself\.", content, re.M):
        return "python"
    if re.search(r"\b(?:int\s+main|void\s+main|printf\s*\()", content):
        return "c"
    return None


def detect_content_type(content: str) -> dict:
    """Return ``{"kind": "code" | "text", "language": str | None}``."""
    lines = [ln.rstrip() for ln in (content or "").splitlines() if ln.strip()]
    code_lines = [ln for ln in lines if not COMMENT_LINE_RE.match(ln)]
    if not code_lines:
        return {"kind": "text", "language": None}

    scores = [_line_code_score(ln) for ln in code_lines]
    prose_scores = [_line_prose_score(ln) for ln in code_lines]
    strong_hits = sum(1 for ln in code_lines if _has_strong_code_pattern(ln))
    code_line_ratio = sum(1 for s in scores if s >= 2) / len(code_lines)
    total_score = sum(scores)
    avg_score = total_score / len(code_lines)
    total_prose_score = sum(prose_scores)

    is_code = total_score > total_prose_score and (
        (strong_hits >= 1 and (code_line_ratio >= 0.35 or total_score >= 5))
        or (code_line_ratio >= 0.6 and avg_score >= 2)
        or (avg_score >= 3.0 and total_score >= 4)
    )
    return {
        "kind": "code" if is_code else "text",
        "language": detect_language(content) if is_code else None,
    }


def validate_content_type(content: str, expected: str) -> None:
    """Raise ValueError with a user-friendly message on a mismatched input."""
    detected = detect_content_type(content)
    if detected["kind"] == expected:
        return
    if expected == "text":
        lang = detected["language"]
        what = f"{lang.capitalize()} code" if lang else "Source code"
        raise ValueError(
            f"This looks like {what}, not plain text. "
            "Please use the Code Analysis module instead."
        )
    raise ValueError(
        "This looks like plain text, not source code. "
        "Please use the Text Analysis module instead."
    )
