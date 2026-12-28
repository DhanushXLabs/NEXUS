"""Module 9 (part): deterministic question generation (offline fallback).

Generates MCQs, true/false and short-answer questions from text, and
concept/issue questions plus debugging tasks from code.
"""

import random
import re

from app.services.text_analyzer import STOPWORDS, WORD_RE, split_sentences


def _rng(seed: str) -> random.Random:
    return random.Random(seed)


def content_words(sentence: str) -> list[str]:
    return [
        w for w in WORD_RE.findall(sentence.lower())
        if len(w) >= 4 and w not in STOPWORDS
    ]


# ------------------------------------------------------------------ text ---
def generate_text_questions(content: str, keywords_meta: list[dict],
                            n: int = 5, seed: str = "") -> list[dict]:
    rng = _rng(seed or content[:64])
    all_sentences = split_sentences(content)
    sentences = [s for s in all_sentences
                 if len(WORD_RE.findall(s)) >= 8]
    if not sentences:
        # Short material: accept shorter sentences so verification still works.
        sentences = [s for s in all_sentences
                     if len(WORD_RE.findall(s)) >= 3]
    if not sentences:
        sentences = all_sentences
    pool: list[str] = []
    for item in (keywords_meta or []):
        word = item.get("word") if isinstance(item, dict) else str(item)
        if word and word not in pool:
            pool.append(word)
    if len(pool) < 3:
        extra = content_words(content)
        for w in extra:
            if w not in pool:
                pool.append(w)
    questions: list[dict] = []
    qnum = 0

    def nxt() -> str:
        nonlocal qnum
        qnum += 1
        return f"q{qnum}"

    def mcq(i: int) -> dict | None:
        if len(pool) < 4 or not sentences:
            return None
        for _ in range(10):  # find a sentence holding a pool keyword
            sent = rng.choice(sentences)
            cands = [k for k in pool if re.search(r"\b" + re.escape(k) + r"\b",
                                                 sent, re.IGNORECASE)]
            if cands:
                break
        else:
            return None
        correct = rng.choice(cands)
        distract = rng.sample([k for k in pool if k != correct], 3)
        options = distract + [correct]
        rng.shuffle(options)
        blanked = re.sub(r"\b" + re.escape(correct) + r"\b", "_____", sent,
                         count=1, flags=re.IGNORECASE)
        return {
            "question_id": nxt(), "type": "mcq",
            "question": f"Fill in the blank: {blanked}",
            "options": options,
            "correct_index": options.index(correct),
            "topic": correct,
            "explanation": f"The correct term is '{correct}'.",
            "expected_keywords": [correct],
        }

    def true_false(i: int) -> dict | None:
        if len(pool) < 2 or not sentences:
            return None
        sent = rng.choice(sentences)
        cands = [k for k in pool if re.search(r"\b" + re.escape(k) + r"\b",
                                              sent, re.IGNORECASE)]
        if cands and rng.random() < 0.5:
            correct = rng.choice(cands)
            others = [k for k in pool if k != correct]
            if not others:
                return None
            wrong = rng.choice(others)
            statement = re.sub(r"\b" + re.escape(correct) + r"\b", wrong, sent,
                               count=1, flags=re.IGNORECASE)
            return {
                "question_id": nxt(), "type": "true_false",
                "question": f"True or false: {statement}",
                "correct_bool": False, "topic": correct,
                "explanation": f"False. The text says '{correct}', not '{wrong}'.",
                "expected_keywords": [correct],
            }
        topic_words = content_words(sent)
        return {
            "question_id": nxt(), "type": "true_false",
            "question": f"True or false: {sent}",
            "correct_bool": True,
            "topic": (topic_words[0] if topic_words else "Comprehension"),
            "explanation": "True. This is stated in your material.",
            "expected_keywords": topic_words[:4],
        }

    def short(i: int) -> dict | None:
        if not sentences:
            return None
        sent = sentences[i % len(sentences)]
        keys = content_words(sent)[:8]
        return {
            "question_id": nxt(), "type": "short",
            "question": f"In your own words, explain: \"{sent}\"",
            "topic": (keys[0] if keys else "Comprehension"),
            "explanation": f"Key points: {', '.join(keys[:5])}.",
            "expected_keywords": keys,
        }

    makers = [mcq, short, true_false]
    i = 0
    guard = 0
    while len(questions) < n and guard < n * 10:
        guard += 1
        q = makers[i % 3](i)
        i += 1
        if q:
            questions.append(q)
    return questions


# ------------------------------------------------------------------ code ---
ISSUE_DISTRACTORS = [
    "A syntax error that stops execution",
    "No issues were found at all",
    "An SQL injection vulnerability",
    "A missing library import",
]


def generate_code_questions(content: str, language: str, metrics: dict,
                            n: int = 5, seed: str = "") -> list[dict]:
    rng = _rng(seed or content[:64])
    funcs = metrics.get("functions", []) or []
    issues = metrics.get("issues", []) or []
    questions: list[dict] = []
    qnum = 0

    def nxt() -> str:
        nonlocal qnum
        qnum += 1
        return f"q{qnum}"

    if funcs:
        f = max(funcs, key=lambda x: x.get("complexity", 0))
        c = f.get("complexity", 1)
        opts = sorted({c, c + 1, c + 2, max(1, c - 1)})[:4]
        while len(opts) < 4:
            opts.append(opts[-1] + 1)
        opts = opts[:4]
        rng.shuffle(opts)
        questions.append({
            "question_id": nxt(), "type": "mcq",
            "question": f"What is the cyclomatic complexity of function "
                        f"'{f['name']}'?",
            "options": [str(o) for o in opts],
            "correct_index": opts.index(c),
            "topic": f["name"],
            "explanation": f"Measured complexity of '{f['name']}' is {c}.",
            "expected_keywords": [f["name"], "complexity"],
        })

        g = rng.choice(funcs)
        parts = g["name"].replace("_", " ")
        questions.append({
            "question_id": nxt(), "type": "short",
            "question": f"Explain what function '{g['name']}' does, using its "
                        f"name and arguments ({', '.join(g.get('args', []) or ['none'])}).",
            "topic": g["name"],
            "explanation": f"Relate the name '{parts}' and its arguments to the code logic.",
            "expected_keywords": (parts.split() + list(g.get("args", [])))[:8],
        })

        h = rng.choice(funcs)
        has_doc = bool(h.get("has_docstring"))
        questions.append({
            "question_id": nxt(), "type": "true_false",
            "question": f"True or false: function '{h['name']}' has a docstring.",
            "correct_bool": has_doc,
            "topic": h["name"],
            "explanation": ("True." if has_doc else "False.") + " Check the function definition.",
            "expected_keywords": [h["name"], "docstring"],
        })

    for issue in issues[:2]:
        short_issue = issue if len(issue) <= 90 else issue[:87] + "..."
        distract = [d for d in ISSUE_DISTRACTORS
                    if len(set(content_words(d)) & set(content_words(issue))) <= 1][:3]
        while len(distract) < 3:
            distract.append("An unused variable")
        options = (distract + [short_issue])[:4]
        rng.shuffle(options)
        questions.append({
            "question_id": nxt(), "type": "mcq",
            "question": "Which of these was reported in your code analysis?",
            "options": options,
            "correct_index": options.index(short_issue),
            "topic": "Code quality",
            "explanation": f"Reported: {short_issue}",
            "expected_keywords": content_words(issue)[:6],
        })
        if len(questions) >= n + 1:
            break
        questions.append({
            "question_id": nxt(), "type": "short",
            "question": f"A code issue was reported: \"{short_issue}\" "
                        f"Explain why this is a problem and how to fix it.",
            "topic": "Debugging",
            "explanation": f"Address: {short_issue}",
            "expected_keywords": content_words(issue)[:8],
        })
        if len(questions) >= n + 1:
            break

    if not questions:
        questions.append({
            "question_id": nxt(), "type": "short",
            "question": "Summarize what this program does and name one "
                        "possible improvement.",
            "topic": "Comprehension",
            "explanation": "Any reasonable summary with an improvement counts.",
            "expected_keywords": content_words(content)[:8],
        })
    return questions[:n]
