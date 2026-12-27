"""Module 4: Programming Code Analyzer.

Python is analyzed with the `ast` module (syntax, complexity, naming,
structure). Other languages use heuristic pattern analysis.
"""

import ast
import re

AI_NOTE = (
    "AI-likelihood is a heuristic estimate based on code-pattern "
    "indicators, not proof of AI authorship."
)

MAX_LINE_LENGTH = 100
GENERIC_NAMES = {
    "data", "result", "results", "temp", "tmp", "output", "response",
    "value", "values", "item", "items", "obj", "foo", "bar", "test",
}

COMMENT_MARKERS = {
    "python": ("#",),
    "java": ("//",),
    "c": ("//",),
    "cpp": ("//",),
    "javascript": ("//",),
    "html": ("<!--",),
    "css": ("/*",),
    "sql": ("--",),
}

SECURITY_PATTERNS = {
    "javascript": [
        (r"\beval\s*\(", "Use of eval() is risky; avoid it."),
        (r"\.innerHTML\s*=", "innerHTML assignment can enable XSS; prefer textContent."),
        (r"document\.write\s*\(", "document.write() is unsafe; use DOM methods."),
    ],
    "python": [
        (r"\beval\s*\(", "Use of eval() is risky; use ast.literal_eval."),
        (r"\bexec\s*\(", "Use of exec() is risky; avoid dynamic code execution."),
        (r"subprocess.*shell\s*=\s*True", "shell=True in subprocess is risky."),
    ],
    "java": [
        (r"Runtime\.getRuntime\(\)\.exec", "Runtime.exec needs careful input sanitizing."),
    ],
    "c": [
        (r"\bgets\s*\(", "gets() is unsafe; use fgets()."),
        (r"\bstrcpy\s*\(", "strcpy() is unsafe; use strncpy()."),
    ],
    "cpp": [
        (r"\bstrcpy\s*\(", "strcpy() is unsafe; prefer std::string."),
    ],
    "sql": [
        (r"(?i)\bselect\s+\*", "SELECT * returns unneeded columns; list columns explicitly."),
    ],
}

SNAKE_RE = re.compile(r"^[a-z_][a-z0-9_]*$")
CLASS_RE = re.compile(r"^[A-Z][a-zA-Z0-9]*$")
CAMEL_RE = re.compile(r"^[a-z][a-zA-Z0-9]*$")


# ---------------------------------------------------------------- Python ---
class _FuncVisitor(ast.NodeVisitor):
    def __init__(self) -> None:
        self.functions: list[dict] = []
        self.classes: list[str] = []
        self.imports = 0
        self._nesting = 0
        self.max_nesting = 0

    def _track_nesting(self, node) -> None:
        self._nesting += 1
        self.max_nesting = max(self.max_nesting, self._nesting)
        self.generic_visit(node)
        self._nesting -= 1

    def visit_FunctionDef(self, node) -> None:
        self.visit_AsyncFunctionDef(node)

    def visit_AsyncFunctionDef(self, node) -> None:
        complexity = 1 + sum(
            1 for n in ast.walk(node)
            if isinstance(n, (ast.If, ast.For, ast.AsyncFor, ast.While,
                              ast.ExceptHandler, ast.IfExp, ast.Assert))
        ) + sum(len(n.values) - 1 for n in ast.walk(node)
                if isinstance(n, ast.BoolOp))
        self.functions.append({
            "name": node.name,
            "lineno": node.lineno,
            "args": [a.arg for a in node.args.args],
            "complexity": complexity,
            "has_docstring": bool(ast.get_docstring(node)),
            "is_async": isinstance(node, ast.AsyncFunctionDef),
        })
        self._track_nesting(node)

    def visit_ClassDef(self, node) -> None:
        self.classes.append(node.name)
        self._track_nesting(node)

    def visit_If(self, node): self._track_nesting(node)
    def visit_For(self, node): self._track_nesting(node)
    def visit_AsyncFor(self, node): self._track_nesting(node)
    def visit_While(self, node): self._track_nesting(node)
    def visit_With(self, node): self._track_nesting(node)
    def visit_Try(self, node): self._track_nesting(node)

    def visit_Import(self, node) -> None:
        self.imports += 1

    def visit_ImportFrom(self, node) -> None:
        self.imports += 1


def _unused_variables(tree: ast.AST) -> list[str]:
    stored: set[str] = set()
    loaded: set[str] = set()
    class_defined: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            for n in ast.walk(node):
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store):
                    # Pydantic fields, enum members, etc. are used as attributes.
                    class_defined.add(n.id)
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Store):
                stored.add(node.id)
            elif isinstance(node.ctx, ast.Load):
                loaded.add(node.id)
    return sorted(
        n for n in (stored - loaded)
        if not n.startswith("_") and len(n) > 1
        and not n.isupper()  # module-level CONSTANTS are meant for import
        and n not in class_defined
    )


def _duplicate_blocks(lines: list[str], window: int = 5) -> int:
    norm = [
        re.sub(r"\s+", " ", ln.strip())
        for ln in lines
    ]
    norm = [ln for ln in norm if ln and not ln.startswith("#")]
    if len(norm) < window:
        return 0
    seen: set[str] = set()
    dups = 0
    for i in range(len(norm) - window + 1):
        block = "\n".join(norm[i:i + window])
        h = str(hash(block))
        if h in seen:
            dups += 1
        seen.add(h)
    return dups


def analyze_python(code: str) -> dict:
    lines = code.splitlines()
    loc_total = len(lines)
    loc_blank = sum(1 for ln in lines if not ln.strip())
    loc_comment = sum(1 for ln in lines if ln.strip().startswith("#"))
    loc_code = loc_total - loc_blank - loc_comment

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return _base_result(
            language="python", syntax_ok=False,
            syntax_error=f"Syntax error at line {exc.lineno}: {exc.msg}",
            loc_total=loc_total, loc_code=loc_code,
            loc_blank=loc_blank, loc_comment=loc_comment,
            quality_score=20.0,
        )

    visitor = _FuncVisitor()
    visitor.visit(tree)

    complexities = [f["complexity"] for f in visitor.functions]
    max_cc = max(complexities) if complexities else 0
    avg_cc = round(sum(complexities) / len(complexities), 1) if complexities else 0
    if max_cc <= 5:
        complexity_label = "Low"
    elif max_cc <= 10:
        complexity_label = "Moderate"
    else:
        complexity_label = "High"

    issues: list[str] = []
    recommendations: list[str] = []

    for f in visitor.functions:
        if not SNAKE_RE.match(f["name"]) and not (
            f["name"].startswith("__") and f["name"].endswith("__")
        ):
            issues.append(f"Function '{f['name']}' (line {f['lineno']}) is not snake_case.")
        if f["complexity"] > 10:
            issues.append(
                f"Function '{f['name']}' complexity is {f['complexity']} (high); split it."
            )
        if len(lines) >= 0 and _func_length(lines, f) > 50:
            issues.append(f"Function '{f['name']}' is long; consider splitting it.")
        if not f["has_docstring"]:
            recommendations.append(
                f"Add a docstring to function '{f['name']}' (line {f['lineno']})."
            )
    for cls in visitor.classes:
        if not CLASS_RE.match(cls):
            issues.append(f"Class '{cls}' should use CamelCase naming.")

    single_letter = sorted({
        n.id for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
        and len(n.id) == 1 and n.id not in {"_", "i", "j", "k"}
    })
    if single_letter:
        issues.append(f"Single-letter variable names used: {', '.join(single_letter)}.")

    for var in _unused_variables(tree)[:10]:
        issues.append(f"Variable '{var}' is assigned but never used.")

    long_lines = sum(1 for ln in lines if len(ln) > MAX_LINE_LENGTH)
    if long_lines:
        issues.append(f"{long_lines} line(s) exceed {MAX_LINE_LENGTH} characters.")

    dups = _duplicate_blocks(lines)
    if dups:
        issues.append(f"{dups} duplicated code block(s) detected; extract a function.")

    if visitor.max_nesting >= 4:
        issues.append(
            f"Maximum nesting depth is {visitor.max_nesting}; flatten nested blocks."
        )

    comment_ratio = (loc_comment / loc_total) if loc_total else 0
    if loc_total > 20 and comment_ratio < 0.05:
        recommendations.append("Add comments/docstrings to explain the logic.")

    for pattern, msg in SECURITY_PATTERNS["python"]:
        if re.search(pattern, code):
            issues.append("Security: " + msg)

    if not issues and not recommendations:
        recommendations.append("Code looks clean; no major issues detected.")

    quality = 100.0
    quality -= 8 * sum("complexity is" in i for i in issues)
    quality -= 4 * sum("snake_case" in i or "CamelCase" in i for i in issues)
    quality -= 3 * len([i for i in issues if "never used" in i])
    quality -= 5 * (1 if dups else 0)
    quality -= 5 * (1 if visitor.max_nesting >= 4 else 0)
    quality -= 3 * (1 if long_lines else 0)
    quality = round(max(0.0, min(100.0, quality)), 1)

    local_names = [
        n.id for n in ast.walk(tree)
        if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)
    ]
    all_names = [f["name"] for f in visitor.functions] + visitor.classes + local_names
    generic = sum(1 for n in all_names if n.lower() in GENERIC_NAMES)
    commented_code = sum(
        1 for ln in lines if re.match(r"\s*#.*[()=;{]\s*\w", ln)
    )
    has_todo = bool(re.search(r"#\s*(TODO|FIXME|XXX|HACK)", code))
    snake = sum(1 for n in all_names if SNAKE_RE.match(n))
    camel = sum(1 for n in all_names if CAMEL_RE.match(n) and not SNAKE_RE.match(n))
    mixed_style = snake > 0 and camel > 0
    long_funcs = any(_func_length(lines, f) > 50 for f in visitor.functions)
    prints = len(re.findall(r"^\s*print\s*\(", code, re.MULTILINE))

    ai_score = 30.0
    ai_signals: list[str] = []
    human_signals: list[str] = []
    generic_names = sorted({n for n in all_names if n.lower() in GENERIC_NAMES})
    ai_score += min(32.0, generic * 8)
    if generic_names:
        ai_signals.append(f"Generic names: {', '.join(generic_names[:4])}")
    try:
        module_doc = bool(ast.get_docstring(tree))
    except Exception:
        module_doc = False
    if module_doc:
        ai_score += 5
        ai_signals.append("Module docstring")
    if visitor.functions and all(f["has_docstring"] for f in visitor.functions):
        ai_score += 10
        ai_signals.append("Every function documented")
    # Google-style docstring sections (Args/Returns/Raises) — an AI staple.
    structured = False
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            doc = (ast.get_docstring(node) or "").lower()
            sections = sum(s in doc for s in (
                "args:", "arguments:", "returns:", "yields:",
                "raises:", "example", "params:", "parameters:",
            ))
            if sections >= 2:
                structured = True
                break
    if structured:
        ai_score += 12
    # Defensive completeness: isinstance checks combined with raises.
    has_isinstance = any(
        isinstance(n, ast.Call) and getattr(n.func, "id", "") == "isinstance"
        for n in ast.walk(tree)
    )
    has_raise = any(isinstance(n, ast.Raise) for n in ast.walk(tree))
    if has_isinstance and has_raise:
        ai_score += 4
    typed = sum(
        1 for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        and node.args.args
        and all(a.annotation is not None for a in node.args.args)
    )
    ai_score += min(12.0, typed * 4)
    if typed:
        ai_signals.append(f"Type hints on {typed} function(s)")
    if structured:
        ai_signals.append("Google-style docstring sections (Args/Returns/...)")
    if has_isinstance and has_raise:
        ai_signals.append("Defensive type checks with raises")
    if not has_todo:
        ai_score += 5
        ai_signals.append("No TODOs or fixmes")
    else:
        ai_score -= 8
        human_signals.append("Leftover TODOs")
    if single_letter:
        # Short single-letter names in typed/compact code are normal in AI
        # output too (e.g. mathematical loops); only treat them as a strong
        # human marker in untyped code.
        if typed:
            ai_score -= 3
        else:
            ai_score -= 8
            human_signals.append(f"Single-letter names: {', '.join(single_letter[:5])}")
    # Suspicious polish: no comments, TODOs, prints or sloppy names, with
    # consistent naming — typical of generated code. Only meaningful for
    # files with real logic (functions); pure config/data files are skipped.
    polish_points = sum([
        loc_comment == 0,
        not has_todo,
        prints == 0,
        not single_letter,
        not mixed_style,
    ])
    if loc_total >= 5 and polish_points >= 4 and visitor.functions:
        ai_score += 8
        ai_signals.append("Suspiciously polished: no comments, TODOs or debug output")
    # Beyond-beginner sophistication in compact code.
    sophisticated = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Compare) and len(node.ops) > 1:
            sophisticated = True  # chained comparison, e.g. 0 < x <= n
            break
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            if node.args.defaults or node.args.kw_defaults:
                sophisticated = True  # default arguments
                break
    if sophisticated:
        ai_score += 6
        ai_signals.append("Idiomatic touches (chained comparisons/default args)")
    # Common AI boilerplate patterns in Python.
    py_patterns = [
        (r"^\s*from\s+(?:dataclasses|typing|pathlib|abc|collections)\s+import\b",
         5, "Standard library/typing boilerplate imports"),
        (r"\bf[\"']", 4, "f-string formatting"),
        (r"^if\s+__name__\s*==\s*[\"']__main__[\"']\s*:", 4, "Main-guard entry point"),
        (r"\braise\s+(?:ValueError|TypeError|KeyError)\b", 3, "Defensive argument validation"),
        (r"\[[^\]]+\s+for\s+\w+\s+in\s+[^\]]+\]", 3, "Comprehension style"),
        (r"^\s*with\s+open\(", 3, "Context-manager resource handling"),
    ]
    for pattern, points, label in py_patterns:
        if re.search(pattern, code, re.MULTILINE):
            ai_score += points
            ai_signals.append(label)
    if commented_code:
        ai_score -= 8  # leftover commented-out code
        human_signals.append("Commented-out code leftovers")
    if mixed_style:
        ai_score -= 6
        human_signals.append("Mixed naming styles")
    if long_funcs:
        ai_score -= 6  # AI code is usually modular
        human_signals.append("Overlong functions")
    ai_score -= min(6.0, prints * 2)  # debug prints = human
    if prints:
        human_signals.append(f"Debug print statements ({prints})")
    if not human_signals and len(ai_signals) >= 2 and loc_code >= 5:
        ai_score += 7
        ai_signals.append("Polished, consistent implementation")
    ai_likelihood = int(round(max(5.0, min(95.0, ai_score))))
    ai_verdict, ai_confidence = _verdict(
        ai_likelihood, "high" if loc_total >= 50 else ("medium" if loc_total >= 15 else "low")
    )

    return {
        **_base_result(
            language="python", syntax_ok=True, syntax_error=None,
            loc_total=loc_total, loc_code=loc_code,
            loc_blank=loc_blank, loc_comment=loc_comment,
            quality_score=quality,
        ),
        "functions": [
            {"name": f["name"], "lineno": f["lineno"],
             "complexity": f["complexity"], "args": f["args"],
             "has_docstring": f["has_docstring"]}
            for f in visitor.functions
        ],
        "classes": visitor.classes,
        "imports": visitor.imports,
        "complexity": {
            "max": max_cc, "average": avg_cc, "label": complexity_label,
        },
        "max_nesting": visitor.max_nesting,
        "comment_ratio": round(comment_ratio, 3),
        "duplicate_blocks": dups,
        "ai_likelihood": ai_likelihood,
        "ai_verdict": ai_verdict,
        "ai_confidence": ai_confidence,
        "ai_signals": ai_signals,
        "human_signals": human_signals,
        "ai_note": AI_NOTE,
        "issues": issues,
        "recommendations": recommendations,
    }


def _func_length(lines: list[str], func: dict) -> int:
    start = func["lineno"] - 1
    indent = len(lines[start]) - len(lines[start].lstrip()) if start < len(lines) else 0
    count = 0
    for ln in lines[start + 1:]:
        if ln.strip() and (len(ln) - len(ln.lstrip())) <= indent:
            break
        count += 1
    return count


def _commented_out_code(code: str, language: str) -> int:
    """Count comment lines that contain code-like syntax (leftover debug code)."""
    markers = COMMENT_MARKERS.get(language, ("//",))
    count = 0
    for ln in code.splitlines():
        stripped = ln.strip()
        if not any(stripped.startswith(m) for m in markers):
            continue
        body = stripped.lstrip("/#*").strip()
        if len(body) >= 3 and re.search(r"[()=;{}]|=>|\b(return|const|let|var|def|print)\b", body):
            count += 1
    return count


def _mixed_indentation(lines: list[str]) -> bool:
    tabs = sum(1 for ln in lines if ln.startswith("\t"))
    spaces = sum(1 for ln in lines if ln.startswith(" "))
    return tabs > 0 and spaces > 0


def _generic_language_signals(code: str, language: str) -> tuple[float, list[str], list[str]]:
    """AI/human pattern signals for non-Python languages."""
    lines = code.splitlines()
    lowered = code.lower()
    ai_delta = 0.0
    ai_signals: list[str] = []
    human_signals: list[str] = []

    def add_ai(points: float, label: str) -> None:
        nonlocal ai_delta
        ai_delta += points
        ai_signals.append(label)

    # Consistent mechanical formatting (AI output is rarely messy).
    non_blank = [ln for ln in lines if ln.strip()]
    indents = [len(ln) - len(ln.lstrip(" \t")) for ln in non_blank]
    uniform_indent = not _mixed_indentation(lines) and (
        not indents or all(i % 2 == 0 for i in indents)
    )
    if len(non_blank) >= 4 and uniform_indent:
        add_ai(5, "Consistent indentation and formatting")
    if language in ("java", "c", "cpp", "javascript", "css") and len(non_blank) >= 3:
        code_lines = [
            ln.strip() for ln in non_blank
            if not ln.strip().startswith(COMMENT_MARKERS.get(language, ("//",)))
        ]
        if code_lines and sum(ln.endswith(";") or ln.endswith("{") or ln.endswith("}") for ln in code_lines) / len(code_lines) > 0.8:
            add_ai(4, "Uniform statement termination")

    if re.search(r"/\*\*[\s\S]*?\*/", code) and re.search(r"@(?:param|returns?|throws?)\b", code):
        add_ai(7, "Structured JSDoc/JavaDoc blocks")
    else:
        prose_comments = sum(
            1 for ln in non_blank
            if ln.strip().startswith(COMMENT_MARKERS.get(language, ("//",)))
            and not re.search(r"[()=;{}]|=>|\b(?:return|const|let|var|def)\b",
                              ln.strip().lstrip("/#*"))
        )
        if prose_comments >= 2 and len(non_blank) >= 8:
            ai_delta += 3
            ai_signals.append("Consistent explanatory comments")

    if language == "javascript":
        if re.search(r"=>", code):
            add_ai(5, "Arrow-function style")
        if re.search(r"\.(?:filter|map|reduce|find|some|every)\s*\(", code):
            add_ai(5, "Functional array chains (filter/map/reduce)")
        if re.search(r"\b(?:typeof|instanceof|Array\.isArray|null)\b", code):
            add_ai(4, "Defensive type/null checks")
        if re.search(r"^\s*(?:export|module\.exports)\b", code, re.M):
            add_ai(3, "Clean module export boilerplate")
    elif language in ("java", "c", "cpp"):
        if re.search(r"\b(?:throw new|raise|return\s+new)\b|\b(?:std::runtime_error|IllegalArgumentException)\b", code):
            add_ai(6, "Defensive exception/error handling")
        if re.search(r"\b(?:try|catch|finally)\b", code):
            add_ai(4, "Standard try/catch scaffolding")
        if re.search(r"^\s*private\s+(?:final\s+)?\w+", code, re.M):
            add_ai(5, "Encapsulated fields with access modifiers")
        if language == "java" and re.search(r"\b(?:public|private|protected)\s+\w+\s*\([^)]*\)\s*\{", code):
            add_ai(5, "Class constructor/method boilerplate")
        if re.search(r"@Override\b", code):
            add_ai(4, "Override annotations")
        if language in ("c", "cpp") and re.search(r"^\s*#include\s*[<\"](?:iostream|vector|string|stdlib\.h|stdio\.h|stdbool\.h)", code, re.M):
            add_ai(3, "Standard library header boilerplate")
    elif language == "html":
        if re.search(r"<\s*(?:header|nav|main|section|footer|article)\b", lowered):
            add_ai(6, "Semantic HTML5 landmark structure")
        if re.search(r"\b(?:class|aria-label|role)\s*=", lowered):
            add_ai(3, "Semantic classes/accessibility attributes")
    elif language == "css":
        if re.search(r"--[a-z-]+\s*:", code):
            add_ai(5, "CSS custom properties")
        if re.search(r"\b(?:display\s*:\s*(?:flex|grid)|@media|:root)\b", lowered):
            add_ai(5, "Modern layout/responsive boilerplate")
    elif language == "sql":
        if re.search(r"\b(?:left|inner|right)\s+join\b", lowered):
            add_ai(6, "Explicit JOIN clauses")
        if re.search(r"\b(?:group\s+by|order\s+by|having)\b", lowered):
            add_ai(6, "Structured GROUP BY/ORDER BY query")
        if re.search(r"\b[a-z_]+\s+(?:as\s+)?[a-z]+_?(?:count|id|total)\b", lowered):
            add_ai(4, "Column aliasing")
        if re.search(r"\b(?:SELECT|FROM|WHERE|JOIN|GROUP BY|ORDER BY)\b", code):
            add_ai(5, "Uppercase SQL keyword style")
        if re.search(r"^\s*SELECT\s+(?!\*)", code, re.I | re.M):
            add_ai(4, "Explicit column selection")
        if re.search(r"^\s*WITH\s+\w+\s+AS\s*\(", code, re.I | re.M):
            add_ai(5, "CTE query structure")

    debug_hits = len(re.findall(r"\bconsole\.log\s*\(|\bprintf\s*\(|\bSystem\.out\.println\s*\(|\bprint\s*\(", code))
    if debug_hits:
        ai_delta -= min(10.0, 3 * debug_hits)
        human_signals.append(f"Debug output statements ({debug_hits})")
    commented = _commented_out_code(code, language)
    if commented:
        ai_delta -= min(8.0, 2 * commented)
        human_signals.append(f"Commented-out code ({commented})")
    if _mixed_indentation(lines):
        ai_delta -= 6
        human_signals.append("Mixed tabs/spaces indentation")
    if re.search(r"\b[a-z]\s*=\s*[^=]", code) and len(non_blank) >= 4:
        ai_delta -= 3
        human_signals.append("Single-letter variable names")
    todos = len(re.findall(r"TODO|FIXME|XXX|HACK", code, re.IGNORECASE))
    if not todos and len(non_blank) >= 6:
        ai_delta += 4
        ai_signals.append("No TODOs or fixmes")

    return ai_delta, ai_signals, human_signals


def _base_result(**kwargs) -> dict:
    kwargs.setdefault("issues", ["Code could not be parsed; fix the syntax error first."]
                      if not kwargs.get("syntax_ok", True) else [])
    kwargs.setdefault("recommendations", [])
    kwargs.setdefault("ai_likelihood", 50)
    kwargs.setdefault("ai_verdict", "Uncertain - mixed signals")
    kwargs.setdefault("ai_confidence", "low")
    kwargs.setdefault("ai_signals", [])
    kwargs.setdefault("human_signals", [])
    kwargs.setdefault("ai_note", AI_NOTE)
    kwargs.setdefault("complexity", {"max": 0, "average": 0, "label": "Unknown"})
    return kwargs


# ------------------------------------------------------------- Generic -----
FUNC_HINTS = {
    "java": [r"\b(public|private|protected)?\s*\w+\s+\w+\s*\([^;]*\)\s*\{"],
    "c": [r"^\s*\w[\w\s\*]+\s+\w+\s*\([^;]*\)\s*\{"],
    "cpp": [r"^\s*\w[\w\s\*&:<>]+\s+\w+\s*\([^;]*\)\s*\{"],
    "javascript": [r"\bfunction\s+\w+\s*\(", r"=>", r"\b(const|let|var)\s+\w+\s*=\s*(\([^)]*\)|\w+)\s*=>"],
    "html": [r"<\s*(div|section|form|table|header|footer|main|nav)[\s>]"],
    "css": [r"^[^{]+\{\s*$"],
    "sql": [r"(?i)\b(create\s+table|select|insert\s+into|update\s+\w+\s+set)\b"],
}


def analyze_generic(code: str, language: str) -> dict:
    lines = code.splitlines()
    loc_total = len(lines)
    loc_blank = sum(1 for ln in lines if not ln.strip())
    markers = COMMENT_MARKERS.get(language, ("//",))
    loc_comment = sum(
        1 for ln in lines if ln.strip().startswith(markers)
    )
    loc_code = loc_total - loc_blank - loc_comment

    issues: list[str] = []
    recommendations: list[str] = []

    syntax_ok, syntax_error = True, None
    if language in ("java", "c", "cpp", "javascript", "css"):
        if lines and sum(ln.count("{") for ln in lines) != sum(ln.count("}") for ln in lines):
            syntax_ok = False
            syntax_error = "Unbalanced curly braces detected."
            issues.append(syntax_error + " Fix brace matching first.")
    if language == "html":
        opens = len(re.findall(r"<\s*(div|p|section|form|table|ul|ol|li|span|a)\b", code))
        closes = len(re.findall(r"<\s*/\s*(div|p|section|form|table|ul|ol|li|span|a)\s*>", code))
        if opens != closes:
            issues.append(f"Possibly unbalanced HTML tags (open={opens}, close={closes}).")

    func_count = 0
    for pattern in FUNC_HINTS.get(language, []):
        func_count += len(re.findall(pattern, code, re.MULTILINE))

    camel = len(re.findall(r"\b[a-z]+[A-Z][a-zA-Z0-9]*\b", code))
    snake = len(re.findall(r"\b[a-z]+_[a-z0-9_]+\b", code))
    if camel and snake and abs(camel - snake) < max(camel, snake) * 0.5:
        issues.append("Mixed naming styles (camelCase + snake_case); pick one.")

    long_lines = sum(1 for ln in lines if len(ln) > MAX_LINE_LENGTH)
    if long_lines:
        issues.append(f"{long_lines} line(s) exceed {MAX_LINE_LENGTH} characters.")

    dups = _duplicate_blocks(lines)
    if dups:
        issues.append(f"{dups} duplicated code block(s) detected; extract a function.")

    if re.search(r"TODO|FIXME|XXX|HACK", code):
        recommendations.append("Resolve TODO/FIXME comments left in the code.")

    for pattern, msg in SECURITY_PATTERNS.get(language, []):
        if re.search(pattern, code):
            issues.append("Security: " + msg)

    comment_ratio = (loc_comment / loc_total) if loc_total else 0
    if loc_total > 20 and comment_ratio < 0.05:
        recommendations.append("Add comments to explain the logic.")
    if not issues and not recommendations:
        recommendations.append("Code looks clean; no major issues detected.")

    quality = 100.0
    if not syntax_ok:
        quality = 30.0
    quality -= 5 * (1 if dups else 0)
    quality -= 3 * (1 if long_lines else 0)
    quality -= 4 * sum("Security" in i for i in issues)
    quality = round(max(0.0, min(100.0, quality)), 1)

    generic_names = sorted({
        m.lower() for m in re.findall(
            r"\b(data|result|results|temp|tmp|output|response|value|values|item|items|"
            r"obj|foo|bar|test|list|arr|handler|callback)\b",
            code, re.IGNORECASE,
        )
    })
    ai_score = 30.0 + min(18.0, len(generic_names) * 6)
    ai_signals: list[str] = []
    human_signals: list[str] = []
    if generic_names:
        ai_signals.append(f"Generic names: {', '.join(generic_names[:4])}")
    pattern_delta, pattern_ai, pattern_human = _generic_language_signals(code, language)
    ai_score += pattern_delta
    ai_signals.extend(pattern_ai)
    human_signals.extend(pattern_human)
    if re.search(r"TODO|FIXME|XXX|HACK", code, re.IGNORECASE):
        ai_score -= 8
        human_signals.append("Leftover TODOs")
    if camel and snake:
        ai_score -= 6  # inconsistent human style
        human_signals.append("Mixed naming styles")
    if not human_signals and len(ai_signals) >= 2 and loc_code >= 5:
        ai_score += 8
        ai_signals.append("Polished, consistent implementation")
    ai_likelihood = int(round(max(5.0, min(95.0, ai_score))))
    ai_verdict, ai_confidence = _verdict(
        ai_likelihood, "high" if loc_total >= 50 else ("medium" if loc_total >= 15 else "low")
    )

    if func_count >= 10:
        complexity_label = "High"
    elif func_count >= 5:
        complexity_label = "Moderate"
    else:
        complexity_label = "Low"

    return {
        **_base_result(
            language=language, syntax_ok=syntax_ok, syntax_error=syntax_error,
            loc_total=loc_total, loc_code=loc_code,
            loc_blank=loc_blank, loc_comment=loc_comment,
            quality_score=quality,
        ),
        "functions_detected": func_count,
        "complexity": {"max": 0, "average": 0, "label": complexity_label},
        "comment_ratio": round(comment_ratio, 3),
        "duplicate_blocks": dups,
        "ai_likelihood": ai_likelihood,
        "ai_verdict": ai_verdict,
        "ai_confidence": ai_confidence,
        "ai_signals": ai_signals,
        "human_signals": human_signals,
        "ai_note": AI_NOTE,
        "issues": issues,
        "recommendations": recommendations,
    }


def _verdict(score: int, confidence: str) -> tuple[str, str]:
    if score < 35:
        verdict = "Likely human-written"
    elif score <= 65:
        verdict = "Uncertain - mixed signals"
    else:
        verdict = "Likely AI-assisted"
    return verdict, confidence


def analyze_code(code: str, language: str = "python") -> dict:
    if not code or not code.strip():
        raise ValueError("Code is empty")
    language = (language or "python").lower()
    if language == "python":
        return analyze_python(code)
    if language in COMMENT_MARKERS:
        return analyze_generic(code, language)
    raise ValueError(f"Unsupported language '{language}'")
