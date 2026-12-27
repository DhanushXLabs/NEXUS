"""Module 3: Text Analysis Engine (deterministic, no AI key needed)."""

import re
from collections import Counter

WORD_RE = re.compile(r"[A-Za-z]+(?:'[a-z]+)?")
SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")

STOPWORDS = frozenset(
    """
    a an the and or but if then else when while of at by for with about into
    through during before after above below to from up down in out on off over
    under again further once here there all any both each few more most other
    some such no nor not only own same so than too very can will just should
    now is are was were be been being have has had having do does did doing
    would could ought i you he she it we they them his her its our their this
    that these those am as me my your him us what which who whom whose where
    why how because until while of
    """.split()
)

AI_NOTE = (
    "AI-likelihood is a heuristic estimate based on writing-pattern "
    "indicators, not proof of AI authorship. Formal human writing can "
    "score in the uncertain range; short texts have low confidence."
)

# Phrases strongly associated with AI-generated text (publicly documented
# GPT-style markers). Each hit raises the estimate; none of them alone
# proves anything.
AI_CLICHES = [
    "delve", "tapestry", "landscape", "ever-evolving", "fast-paced world",
    "game changer", "game-changer", "unlock", "unleash", "harness",
    "furthermore", "moreover", "additionally", "consequently",
    "in conclusion", "in summary", "important to note", "worth noting",
    "firstly", "secondly", "testament to", "myriad of", "deep dive",
    "seamless", "cutting-edge", "revolutionize", "transformative",
    "foster", "leverage", "utilize", "vibrant", "bustling", "nestled",
    "pivotal", "crucial role", "boasts", "realm of",
    "revolutionizing", "revolutionized", "delving",
    "ultimately", "in essence", "at its core", "cornerstone",
    "rather than", "essentially",
]

# Lyrical markers of AI "purple prose": stacked similes and metaphors.
# Everyday comparisons are unaffected because these phrases are specific.
LITERARY = [
    "like a", "like an", "as if", "as though", "sea of", "mountain of",
    "tide of", "ocean of", "thicket of", "dance of", "symphony of",
    "save for", "like the",
]

# Elevated literary diction disproportionately common in AI prose.
# Everyday academic words (important, necessary, effective) are excluded
# because humans use them constantly.
ELEVATED = {
    "fundamental", "remarkable", "intricate", "profound", "comprehensive",
    "robust", "elegant", "meticulous", "unprecedented", "multifaceted",
    "exquisite", "indelible", "quintessential", "emblematic",
}

# Informal/discourse markers typical of spontaneous human writing.
HUMAN_MARKERS = [
    "well,", "anyway", "actually", "by the way", "you know", "i mean",
    "sort of", "kind of", "maybe", "perhaps", "honestly", "luckily",
    "surprisingly",
]

PRONOUNS = {"i", "we", "my", "our", "me", "us", "you", "your"}
CONTRACTION_RE = re.compile(
    r"n't\b|'re\b|'ve\b|'ll\b|'d\b|'m\b|\b(it's|that's|there's|what's|let's)\b"
)


def _count_phrase(lowered: str, phrase: str) -> int:
    if " " in phrase or "-" in phrase:
        return lowered.count(phrase)
    return len(re.findall(r"\b" + re.escape(phrase) + r"\b", lowered))


def count_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e"):
        n -= 1
    return max(1, n)


def split_sentences(text: str) -> list[str]:
    parts = SENT_SPLIT_RE.split(text.replace("\n", " "))
    return [p.strip() for p in parts if p.strip()]


def analyze_text(content: str) -> dict:
    text = content.strip()
    if not text:
        raise ValueError("Content is empty")

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    sentences = split_sentences(text)
    words = WORD_RE.findall(text.lower())
    if not sentences or not words:
        raise ValueError("No analyzable sentences found")

    sent_lengths = [len(WORD_RE.findall(s)) for s in sentences]
    total_words = len(words)
    unique_words = len(set(words))
    total_sentences = len(sentences)

    avg_sentence_len = total_words / total_sentences
    syllables = sum(count_syllables(w) for w in words)
    avg_syllables = syllables / total_words if total_words else 0

    # Flesch Reading Ease, clamped to 0-100.
    readability = 206.835 - 1.015 * avg_sentence_len - 84.6 * avg_syllables
    readability = round(max(0.0, min(100.0, readability)), 1)

    type_token = unique_words / total_words if total_words else 0
    complex_words = sum(1 for w in set(words) if count_syllables(w) >= 3)
    complex_ratio = complex_words / unique_words if unique_words else 0

    # Repetition via repeated word trigrams.
    trigrams = [" ".join(t) for t in zip(words, words[1:], words[2:])]
    tri_counts = Counter(trigrams)
    repeated_units = sum(c - 1 for c in tri_counts.values() if c > 1)
    repetition_ratio = (repeated_units / len(trigrams)) if trigrams else 0
    if repetition_ratio < 0.15:
        repetition_level = "Low"
    elif repetition_ratio < 0.35:
        repetition_level = "Medium"
    else:
        repetition_level = "High"
    top_repeated = [
        {"phrase": phrase, "count": count}
        for phrase, count in tri_counts.most_common(5)
        if count > 2
    ]

    # Sentence-length uniformity (coefficient of variation).
    mean_len = sum(sent_lengths) / len(sent_lengths)
    variance = sum((x - mean_len) ** 2 for x in sent_lengths) / len(sent_lengths)
    cv = (variance**0.5 / mean_len) if mean_len else 0

    # Structure score: paragraphing + sentence distribution.
    structure = 70.0
    if len(paragraphs) == 1 and total_sentences > 6:
        structure -= 20
    elif len(paragraphs) >= 3:
        structure += 10
    avg_sent_per_para = total_sentences / max(1, len(paragraphs))
    if avg_sent_per_para > 10:
        structure -= 10
    long_sentences = sum(1 for x in sent_lengths if x > 25)
    if total_sentences and long_sentences / total_sentences > 0.4:
        structure -= 10
    structure = round(max(0.0, min(100.0, structure)), 1)

    quality = round(
        max(
            0.0,
            min(
                100.0,
                0.4 * readability
                + 0.3 * structure
                + 0.2 * (type_token * 100)
                + 0.1 * ((1 - repetition_ratio) * 100),
            ),
        ),
        1,
    )

    # --- Calibrated AI-likelihood estimate (heuristic, not proof) ---
    lowered = text.lower()
    cliche_hits = sum(_count_phrase(lowered, c) for c in AI_CLICHES)
    pronouns = sum(1 for w in words if w in PRONOUNS)
    contractions = len(CONTRACTION_RE.findall(lowered))
    questions = text.count("?") + text.count("!")
    markers = sum(_count_phrase(lowered, m) for m in HUMAN_MARKERS)

    ai_score = 25.0
    ai_signals: list[str] = []
    human_signals: list[str] = []
    if cv < 0.35:
        ai_score += 10  # very uniform sentences
        ai_signals.append("Very uniform sentence lengths")
    elif cv < 0.55:
        ai_score += 4
        ai_signals.append("Fairly uniform sentence lengths")
    if pronouns == 0:
        ai_score += 4
        ai_signals.append("No personal pronouns")
    else:
        ai_score -= min(14.0, 3 * pronouns + 1)
        human_signals.append(f"Personal voice ({pronouns} pronouns)")
    if contractions == 0:
        ai_score += 4
        ai_signals.append("No contractions")
    else:
        ai_score -= min(14.0, 4 + 3 * contractions)
        human_signals.append(f"Natural contractions ({contractions})")
    if questions == 0:
        ai_score += 2
        ai_signals.append("No questions or exclamations")
    else:
        ai_score -= 6
        human_signals.append("Direct questions/exclamations")
    found_cliches = [c for c in AI_CLICHES if _count_phrase(lowered, c) > 0]
    ai_score += min(20.0, 4 * cliche_hits)
    if found_cliches:
        ai_signals.append(
            f"AI-typical phrases ({cliche_hits}): {', '.join(found_cliches[:4])}"
        )
    # Correlative scaffolds ("not only X, but also Y") — an AI staple.
    correlatives = sum(
        1 for s in sentences
        if re.search(r"\bnot only\b.+\bbut\b", s, re.IGNORECASE)
    )
    ai_score += min(12.0, 6 * correlatives)
    if correlatives:
        ai_signals.append(f"'Not only...but also' scaffolds ({correlatives})")
    # Lists of three ("plants, algae, and bacteria").
    triads = len(re.findall(r",\s*[a-z]+\s*,\s*(?:and|or)\s+[a-z]+", lowered))
    ai_score += min(9.0, 3 * triads)
    if triads:
        ai_signals.append(f"Lists of three ({triads})")
    # Participial openers ("By releasing oxygen, ...").
    openers = sum(
        1 for s in sentences
        if re.match(r"\s*(by\s+)?[a-z]+ing\b[^.?!]{0,60},", s, re.IGNORECASE)
    )
    ai_score += min(9.0, 3 * openers)
    if openers:
        ai_signals.append(f"Participial sentence openers ({openers})")
    # Elevated diction density.
    elevated_hits = sum(_count_phrase(lowered, w) for w in ELEVATED)
    elevated_ratio = elevated_hits / total_words if total_words else 0
    if elevated_ratio > 0.03:
        ai_score += 8
        ai_signals.append(f"Elevated literary diction ({elevated_ratio:.1%})")
    elif elevated_ratio > 0.015:
        ai_score += 4
        ai_signals.append(f"Some elevated diction ({elevated_ratio:.1%})")
    # Lyrical purple prose (similes, extended metaphors).
    literary_hits = sum(_count_phrase(lowered, m) for m in LITERARY)
    ai_score += min(15.0, 3 * literary_hits)
    if literary_hits:
        found_lit = [m for m in LITERARY if _count_phrase(lowered, m) > 0]
        ai_signals.append(
            f"Lyrical metaphors/similes ({literary_hits}): "
            f"{', '.join(found_lit[:4])}"
        )
    # Paired adjectives ("long, amber shadows"; enumerations excluded).
    adj_pairs = len(re.findall(
        r"\b(?!(?:and|or)\b)([a-z]+),\s+(?!(?:and|or)\b)([a-z]+)\s+[a-z]+",
        lowered,
    ))
    ai_score += min(6.0, 3 * adj_pairs)
    if adj_pairs:
        ai_signals.append(f"Paired adjectives ({adj_pairs})")
    if complex_ratio > 0.20:
        ai_score += 8
        ai_signals.append("Complex vocabulary")
    elif complex_ratio < 0.10:
        ai_score -= 6
        human_signals.append("Simple everyday vocabulary")
    if type_token > 0.6 and total_words > 100:
        ai_score += 6
        ai_signals.append("Rich formal vocabulary")
    if cv > 0.8:
        ai_score -= 10  # bursty rhythm = human-like
        human_signals.append("Varied, bursty rhythm")
    ai_score -= min(8.0, 2 * markers)
    if markers:
        human_signals.append(f"Conversational markers ({markers})")

    if total_words < 60:
        ai_confidence = "low"
    elif total_words < 150:
        ai_confidence = "medium"
    else:
        ai_confidence = "high"

    ai_likelihood = int(round(max(5.0, min(95.0, ai_score))))
    if ai_likelihood < 35:
        ai_verdict = "Likely human-written"
    elif ai_likelihood <= 65:
        ai_verdict = "Uncertain - mixed signals"
    else:
        ai_verdict = "Likely AI-assisted"

    keywords = [
        {"word": w, "count": c}
        for w, c in Counter(
            w for w in words if w not in STOPWORDS and len(w) >= 4
        ).most_common(10)
    ]

    issues: list[str] = []
    if long_sentences:
        issues.append(
            f"{long_sentences} sentence(s) exceed 25 words and may hurt readability."
        )
    if len(paragraphs) == 1 and total_sentences > 6:
        issues.append("Single paragraph for a long text; split into paragraphs.")
    if repetition_level != "Low":
        issues.append(f"Repetition level is {repetition_level}; check repeated phrases.")
    if type_token < 0.35 and total_words > 100:
        issues.append("Limited vocabulary variety for the text length.")
    if readability < 40:
        issues.append("Readability is low; sentences are long and words are complex.")
    if not issues:
        issues.append("No major structural issues detected.")

    recommendations: list[str] = []
    if long_sentences:
        recommendations.append("Break sentences longer than 25 words into two.")
    if len(paragraphs) == 1 and total_sentences > 6:
        recommendations.append("Organize the text into 3+ paragraphs by idea.")
    if repetition_level != "Low":
        recommendations.append("Replace repeated phrases with synonyms or pronouns.")
    if readability < 60:
        recommendations.append("Prefer shorter sentences and simpler words.")
    recommendations.append(
        "Use the Knowledge Rewriter (Milestone 3) to simplify this text."
    )

    return {
        "counts": {
            "characters": len(text),
            "words": total_words,
            "unique_words": unique_words,
            "sentences": total_sentences,
            "paragraphs": len(paragraphs),
            "avg_sentence_length": round(avg_sentence_len, 1),
            "avg_word_syllables": round(avg_syllables, 2),
        },
        "readability_score": readability,
        "quality_score": quality,
        "structure_score": structure,
        "repetition_level": repetition_level,
        "repetition_ratio": round(repetition_ratio, 3),
        "top_repeated_phrases": top_repeated,
        "vocabulary": {
            "type_token_ratio": round(type_token, 3),
            "complex_word_ratio": round(complex_ratio, 3),
        },
        "ai_likelihood": ai_likelihood,
        "ai_verdict": ai_verdict,
        "ai_confidence": ai_confidence,
        "ai_signals": ai_signals,
        "human_signals": human_signals,
        "ai_note": AI_NOTE,
        "keywords": keywords,
        "sentence_length_variation": round(cv, 3),
        "issues": issues,
        "recommendations": recommendations,
    }
