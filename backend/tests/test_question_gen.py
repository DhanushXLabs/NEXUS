"""Regression tests for deterministic question generation."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.question_gen import generate_text_questions

SHORT_TEXT = (
    "Photosynthesis converts light energy into chemical energy. "
    "Chlorophyll absorbs sunlight. Water splits into oxygen and hydrogen."
)


def test_short_sentences_still_generate_questions():
    questions = generate_text_questions(SHORT_TEXT, [], 5, "seed-1")
    assert len(questions) == 5
    assert all(q["question"] for q in questions)


def test_keywords_accept_dicts_and_strings():
    meta = [{"word": "photosynthesis", "count": 1}, {"word": "chlorophyll", "count": 1},
            {"word": "sunlight", "count": 1}, {"word": "oxygen", "count": 1}]
    by_dict = generate_text_questions(SHORT_TEXT, meta, 5, "seed-2")
    by_str = generate_text_questions(
        SHORT_TEXT, [k["word"] for k in meta], 5, "seed-2"
    )
    assert len(by_dict) == 5
    assert len(by_str) == 5
