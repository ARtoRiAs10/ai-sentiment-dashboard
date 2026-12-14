"""API integration tests (auth, CRUD flows, analytics, rate limiting)."""

import pytest

from app.core.config import settings

POS = "I absolutely love this, wonderful and excellent quality!"


def _analyze(client, text=POS, **kw):
    return client.post("/api/sentiment/analyze", json={"text": text, **kw})


def test_health_is_public(anon_client):
    assert anon_client.get("/health").status_code == 200


def test_anonymous_endpoints_are_401(anon_client):
    assert (
        anon_client.post("/api/sentiment/analyze", json={"text": "hi there friend"}).status_code
        == 401
    )
    assert anon_client.get("/api/analytics/overview").status_code == 401
    assert anon_client.get("/api/sentiment/recent").status_code == 401


def test_analyze_positive_stores_and_returns(client):
    r = _analyze(client)
    assert r.status_code == 200
    body = r.json()
    assert body["sentiment"] == "positive" and body["id"] >= 1
    assert -1.0 <= body["sentiment_score"] <= 1.0


def test_analyze_negation(client):
    assert _analyze(client, "this is not good at all").json()["sentiment"] == "negative"


def test_batch_analyze_stores_all(client):
    payload = {"comments": [{"text": "great love wonderful"}, {"text": "awful terrible hate"}]}
    r = client.post("/api/sentiment/analyze/batch", json=payload)
    assert r.status_code == 200 and len(r.json()) == 2
    assert client.get("/api/analytics/overview").json()["total_comments"] == 2


@pytest.mark.parametrize("text", ["", "   "])
def test_blank_text_rejected(client, text):
    assert client.post("/api/sentiment/analyze", json={"text": text}).status_code == 422


def test_recent_limit_bound(client):
    assert client.get("/api/sentiment/recent?limit=9999").status_code == 422
    assert client.get("/api/sentiment/recent?limit=2").status_code == 200


def test_analytics_endpoints_smoke(client):
    _analyze(client)
    _analyze(client, "terrible awful disappointing product")
    overview = client.get("/api/analytics/overview").json()
    assert overview["total_comments"] == 2
    assert overview["positive_count"] == 1 and overview["negative_count"] == 1
    assert client.get("/api/analytics/sources").status_code == 200
    assert client.get("/api/analytics/timeseries?hours=1").status_code == 200
    assert client.get("/api/analytics/emotions").status_code == 200
    topics = client.get("/api/analytics/topics").status_code
    assert topics == 200


def test_trend_generation_requires_comments(client):
    assert client.post("/api/trends/generate?topic=missing").status_code == 404


def test_trend_generation_after_seed(client):
    _analyze(client, topic="gadgets") if False else None
    r = client.post("/api/sentiment/analyze", json={"text": POS, "topic": "gadgets"})
    assert r.status_code == 200
    r = client.post("/api/trends/generate?topic=gadgets")
    assert r.status_code == 200
    assert r.json()["comment_count"] == 1


def test_llm_model_switch_endpoint(client):
    r = client.put("/api/config/llm/model", json={"model": "openrouter/free"})
    assert r.status_code == 200 and r.json()["model"] == "openrouter/free"
    assert client.get("/api/config/llm").json()["model"] == "openrouter/free"
    assert client.put("/api/config/llm/model", json={"model": "../evil"}).status_code == 422


def test_analyze_rate_limit_returns_429(client, monkeypatch):
    monkeypatch.setattr(settings, "RATE_LIMIT_ENABLED", True)
    statuses = [_analyze(client).status_code for _ in range(35)]
    assert 429 in statuses, statuses


def test_analytics_empty_state(client):
    body = client.get("/api/analytics/overview").json()
    assert body["total_comments"] == 0
    assert client.get("/api/analytics/timeseries?hours=1").json() == []
    assert client.get("/api/analytics/emotions").json() == {}
    assert client.get("/api/analytics/topics").json() == []


def test_topics_and_timeseries_after_seed(client):
    _analyze(client, topic="gadgets")
    _analyze(client, "awful terrible disappointing", topic="gadgets")
    topics = client.get("/api/analytics/topics").json()
    assert topics and topics[0]["topic"] == "gadgets" and topics[0]["count"] == 2
    series = client.get("/api/analytics/timeseries?hours=1").json()
    assert series and series[0]["positive"] == 1 and series[0]["negative"] == 1
    sources = client.get("/api/analytics/sources").json()
    assert sources and sources[0]["total"] == 2


def test_trends_list_endpoint(client):
    _analyze(client, topic="gadgets")
    assert client.post("/api/trends/generate?topic=gadgets").status_code == 200
    trends = client.get("/api/trends/").json()
    assert len(trends) == 1 and trends[0]["topic"] == "gadgets"


def test_stream_live_first_event(client):
    with client.stream("GET", "/api/stream/live") as r:
        assert r.status_code == 200
        first = next(r.iter_lines())
        assert first.startswith("data:")


def test_postgres_url_normalised_to_asyncpg():
    from app.core.config import Settings

    s = Settings(_env_file=None, DATABASE_URL="postgresql://u:p@h:5432/db")
    assert s.DATABASE_URL.startswith("postgresql+asyncpg://")


def test_production_requires_strong_api_key():
    import pytest as _pytest
    from pydantic import ValidationError

    from app.core.config import Settings

    with _pytest.raises(ValidationError):
        Settings(_env_file=None, ENVIRONMENT="production", API_KEY="short")


def test_vercel_sqlite_rewritten_to_tmp(monkeypatch):
    monkeypatch.setenv("VERCEL", "1")
    from app.core.config import Settings

    s = Settings(_env_file=None, DATABASE_URL="sqlite+aiosqlite:///./sentiment.db")
    assert s.DATABASE_URL == "sqlite+aiosqlite:////tmp/sentiment.db"
