"""Module 6: Knowledge Rewriter.

Simplifies complex text into clearer, knowledge-oriented explanations.
Uses the AI provider when a key is configured, otherwise a deterministic
rule-based simplifier (works offline).
"""

import re

from app.services import ai_provider
from app.services.text_analyzer import WORD_RE, split_sentences

SIMPLE_WORDS = {
    "utilize": "use", "utilizes": "uses", "approximately": "about",
    "sufficient": "enough", "commence": "start", "demonstrate": "show",
    "individuals": "people", "individual": "person", "numerous": "many",
    "facilitate": "help", "regarding": "about", "obtain": "get",
    "require": "need", "requires": "needs", "assist": "help",
    "commence": "begin", "purchase": "buy", "reside": "live",
    "attempt": "try", "inquire": "ask", "inform": "tell",
    "depart": "leave", "arrive": "come", "acquire": "gain",
    "comprehend": "understand", "contemplate": "consider",
    "transformative": "better", "revolutionizing": "changing",
    "revolutionize": "change", "seamless": "smooth", "vibrant": "lively",
    "pivotal": "key", "crucial": "important", "leverage": "use",
    "foster": "support", "unlock": "open", "delve": "explore",
    "boasts": "has", "nestled": "located", "bustling": "busy",
}

# Formal/AI-typical connectors replaced with plain equivalents.
CONNECTOR_SWAPS = {
    "furthermore": "also", "moreover": "besides", "additionally": "plus",
    "in addition": "also", "consequently": "so",
    "in conclusion": "to sum up", "in summary": "to sum up",
    "firstly": "first", "secondly": "second",
    "cutting-edge": "modern", "state-of-the-art": "modern",
    "game changer": "major advance", "game-changer": "major advance",
    "ever-evolving landscape of": "world of", "ever-evolving": "changing",
    "a myriad of": "many",
    "deep dive": "close look", "testament to": "proof of",
    "landscape of": "field of", "ultimately": "finally",
}

# Empty filler phrases that add no meaning; safe to delete.
FILLERS = [
    "it is important to note that", "it is worth noting that",
    "it is important to note", "it should be noted that",
]


LONG_PHRASES = {
    r"\bin order to\b": "to",
    r"\bdue to the fact that\b": "because",
    r"\bhas the ability to\b": "can",
    r"\bhave the ability to\b": "can",
    r"\ba large number of\b": "many",
    r"\bin the event that\b": "if",
    r"\bwith regard to\b": "about",
}

SPLIT_WORDS = {"and", "but", "so", "which", "that", "because", "while", "where"}

# Meaning-preserving contractions that give rewritten text a natural tone.
CONTRACT = [
    (r"\bit is\b", "it's"), (r"\bthat is\b", "that's"),
    (r"\bthere is\b", "there's"), (r"\bcannot\b", "can't"),
    (r"\bdo not\b", "don't"), (r"\bdoes not\b", "doesn't"),
    (r"\bdid not\b", "didn't"), (r"\bwill not\b", "won't"),
    (r"\bwould not\b", "wouldn't"), (r"\bshould not\b", "shouldn't"),
    (r"\bcould not\b", "couldn't"), (r"\bhave not\b", "haven't"),
    (r"\bhas not\b", "hasn't"), (r"\bis not\b", "isn't"),
    (r"\bare not\b", "aren't"), (r"\bwas not\b", "wasn't"),
    (r"\bwere not\b", "weren't"), (r"\byou are\b", "you're"),
    (r"\bwe are\b", "we're"), (r"\bthey are\b", "they're"),
]


def _apply_contractions(sent: str) -> tuple[str, int]:
    n = 0
    for pattern, sub in CONTRACT:
        def _fix(m: "re.Match") -> str:
            text = m.group(0)
            return sub.capitalize() if text[:1].isupper() else sub
        sent, c = re.subn(pattern, _fix, sent, flags=re.IGNORECASE)
        n += c
    return sent, n


def _swap_case(pattern: str, simple: str, sent: str) -> tuple[str, int]:
    def _fix(m: "re.Match") -> str:
        return simple.capitalize() if m.group(0)[:1].isupper() else simple
    return re.subn(r"\b" + pattern + r"\b", _fix, sent, flags=re.IGNORECASE)


def _normalize_punctuation(sent: str) -> str:
    return (
        sent.replace("’", "'").replace("‘", "'")
        .replace("“", '"').replace("”", '"')
        .replace("—", "-").replace("–", "-").replace("…", "...")
    )


def _scrub_pass(sentences: list[str]) -> tuple[list[str], list[str]]:
    """Deterministic humanizing pass: plain connectors, no fillers,
    simple words, natural contractions. Safe to run on any English text,
    including AI-generated rewrites."""
    changes: list[str] = []
    swapped, fillers, replaced, contracted = 0, 0, 0, 0
    out: list[str] = []
    for sent in sentences:
        sent = _normalize_punctuation(sent)
        for pattern, simple in sorted(
            CONNECTOR_SWAPS.items(), key=lambda kv: -len(kv[0])
        ):
            sent, c = _swap_case(pattern, simple, sent)
            swapped += c
        for filler in FILLERS:
            sent, c = re.subn(
                r"\b" + filler + r"\b", "", sent, flags=re.IGNORECASE
            )
            fillers += c
        for pattern, simple in LONG_PHRASES.items():
            sent, n = re.subn(pattern, simple, sent, flags=re.IGNORECASE)
            replaced += n
        tokens = re.split(r"(\W+)", sent)
        for i, tok in enumerate(tokens):
            low = tok.lower()
            if low in SIMPLE_WORDS and tok[:1].isalpha():
                sub = SIMPLE_WORDS[low]
                if tok[:1].isupper():
                    sub = sub.capitalize()
                tokens[i] = sub
                replaced += 1
        sent, c = _apply_contractions("".join(tokens))
        contracted += c
        sent = re.sub(r"\s+([.,!?;:])", r"\1", re.sub(r"\s{2,}", " ", sent)).strip()
        if sent:
            sent = sent[0].upper() + sent[1:]
            out.append(sent)
    if swapped:
        changes.append(f"Replaced {swapped} formal connector(s) with plain ones.")
    if fillers:
        changes.append(f"Removed {fillers} empty filler phrase(s).")
    if replaced:
        changes.append(f"Replaced {replaced} complex word(s) with simpler ones.")
    if contracted:
        changes.append(f"Used {contracted} natural contraction(s).")
    return out, changes


def _rule_based_rewrite(text: str) -> tuple[str, list[str]]:
    changes: list[str] = []
    sentences = split_sentences(text)

    # 1. Split sentences longer than 25 words at a natural join.
    out: list[str] = []
    splits = 0
    for sent in sentences:
        words = WORD_RE.findall(sent)
        if len(words) <= 25:
            out.append(sent)
            continue
        parts = re.split(r";\s*|,\s+(?=and\b|but\b|so\b|which\b|because\b|while\b)", sent)
        if len(parts) > 1 and all(len(WORD_RE.findall(p)) >= 4 for p in parts):
            fixed = []
            for p in parts:
                p = p.strip().rstrip(",;")
                if p and p[0].islower() and fixed:
                    p = p[0].upper() + p[1:]
                if p and p[-1] not in ".!?":
                    p += "."
                fixed.append(p)
            out.extend(fixed)
            splits += 1
        else:
            out.append(sent)
    if splits:
        changes.append(f"Split {splits} long sentence(s) into shorter ones.")

    # 2. Replace complex words/phrases with simpler equivalents.
    replaced = 0
    rewritten: list[str] = []
    for sent in out:
        new = sent
        for pattern, simple in LONG_PHRASES.items():
            new, n = re.subn(pattern, simple, new, flags=re.IGNORECASE)
            replaced += n
        tokens = re.split(r"(\W+)", new)
        for i, tok in enumerate(tokens):
            low = tok.lower()
            if low in SIMPLE_WORDS and tok[:1].isalpha():
                sub = SIMPLE_WORDS[low]
                if tok[:1].isupper():
                    sub = sub.capitalize()
                tokens[i] = sub
                replaced += 1
        rewritten.append("".join(tokens))
    if replaced:
        changes.append(f"Replaced {replaced} complex word(s) with simpler ones.")

    # 2b. Swap formal connectors and delete empty filler phrases.
    swapped, fillers = 0, 0
    plain: list[str] = []
    for sent in rewritten:
        # Longer patterns first so phrases win over single words.
        for pattern, simple in sorted(
            CONNECTOR_SWAPS.items(), key=lambda kv: -len(kv[0])
        ):
            sent, c = _swap_case(pattern, simple, sent)
            swapped += c
        for filler in FILLERS:
            sent, c = re.subn(
                r"\b" + filler + r"\b", "", sent, flags=re.IGNORECASE
            )
            fillers += c
        sent = re.sub(r"\s+([.,!?;:])", r"\1", re.sub(r"\s{2,}", " ", sent)).strip()
        if sent:
            sent = sent[0].upper() + sent[1:]
        plain.append(sent)
    rewritten = [s for s in plain if s]
    if swapped:
        changes.append(f"Replaced {swapped} formal connector(s) with plain ones.")
    if fillers:
        changes.append(f"Removed {fillers} empty filler phrase(s).")

    # 3. Use natural contractions for a human tone (meaning unchanged).
    contracted = 0
    natural: list[str] = []
    for sent in rewritten:
        sent, c = _apply_contractions(sent)
        contracted += c
        natural.append(sent)
    rewritten = natural
    if contracted:
        changes.append(f"Used {contracted} natural contraction(s).")

    # 4. Reorganize into paragraphs (max 3 sentences each).
    paragraphs: list[str] = []
    for i in range(0, len(rewritten), 3):
        paragraphs.append(" ".join(rewritten[i:i + 3]))
    if len(paragraphs) > 1:
        changes.append(f"Reorganized into {len(paragraphs)} short paragraphs.")
    if not changes:
        changes.append("Text was already simple; only light formatting applied.")

    return "\n\n".join(paragraphs), changes


def _ai_rewrite(content: str, issues: list[str]) -> tuple[str, list[str]]:
    system = (
        "You are an expert at rewriting AI-generated text to appear human-written. "
        "Goal: make it pass as human with AI likelihood < 30%. "
        "Rules:\n"
        "- Keep meaning and all facts identical.\n"
        "- Use natural, conversational tone with varied sentence lengths.\n"
        "- Use contractions where natural (don't, can't, it's).\n"
        "- Avoid formulaic phrases and overused AI transitions.\n"
        "- Add slight imperfections in style typical of human writing.\n"
        "- Vary paragraph structure.\n"
        "Output ONLY the rewritten text, no explanations."
    )
    user = f"Rewrite this to be human-like (<30% AI):\n\n{content[:6000]}"
    rewritten = ai_provider.complete(system, user, max_tokens=3000, temperature=0.9)
    scrubbed, changes = _scrub_pass(split_sentences(rewritten))
    paragraphs: list[str] = []
    for i in range(0, len(scrubbed), 3):
        paragraphs.append(" ".join(scrubbed[i:i + 3]))
    changes.append(f"AI-assisted humanization ({ai_provider.provider_name()})")
    return "\n\n".join(paragraphs), changes


def rewrite_text(content: str, issues: list[str] | None = None) -> dict:
    text = content.strip()
    if not text:
        raise ValueError("Content is empty")
    issues = issues or []
    if ai_provider.is_configured():
        try:
            rewritten, changes = _ai_rewrite(text, issues)
            method = ai_provider.provider_name()
        except Exception:
            rewritten, changes = _rule_based_rewrite(text)
            changes.append("AI service failed; used rule-based fallback.")
            method = "rule-based"
    else:
        rewritten, changes = _rule_based_rewrite(text)
        method = "rule-based"
    return {
        "rewritten_content": rewritten,
        "changes": changes,
        "method": method,
    }
