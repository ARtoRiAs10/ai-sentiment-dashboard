"""Unit tests: heuristic sentiment, LLM-result sanitising, model config."""

import pytest

from app.services.openrouter import OpenRouterService

SVC = OpenRouterService()


@pytest.mark.parametrize(
    "text,expected",
    [
        ("I love this wonderful product", "positive"),
        ("terrible awful worst experience", "negative"),
        ("the meeting starts at noon tomorrow", "neutral"),
        ("this is not good at all", "negative"),  # negation regression
        ("not bad, actually decent", "positive"),  # negation regression
        ("never hate this, always love it", "positive"),
    ],
)
def test_heuristic_sentiment(text, expected):
    assert SVC._heuristic_sentiment(text)["sentiment"] == expected


@pytest.mark.parametrize(
    "raw,exp_sent,exp_score,exp_conf",
    [
        (
            {"sentiment": "positive", "score": 2.5, "confidence": 7, "emotions": {"joy": 0.8}},
            "positive",
            1.0,
            1.0,
        ),
        (
            {"sentiment": "angry", "score": "high", "confidence": None, "emotions": "nope"},
            "neutral",
            0.0,
            0.5,
        ),
        ("not-a-dict", "neutral", 0.0, 0.5),
        ({}, "neutral", 0.0, 0.5),
    ],
)
def test_clean_result_sanitises_llm_json(raw, exp_sent, exp_score, exp_conf):
    cleaned = OpenRouterService._clean_result(raw)
    assert cleaned["sentiment"] == exp_sent
    assert cleaned["score"] == exp_score
    assert cleaned["confidence"] == exp_conf


def test_clean_emotions_clamps_and_skips_garbage():
    assert OpenRouterService._clean_emotions({"joy": "0.5", "bad": "x"}) == {"joy": 0.5}
    assert OpenRouterService._clean_emotions(None) == {}


def test_set_model_switches_runtime_model():
    svc = OpenRouterService()
    svc.set_model("openrouter/free")
    assert svc.model == "openrouter/free"
