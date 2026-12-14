import pytest
from pytest_bdd import given, parsers, scenario, then, when


@scenario("sentiment.feature", "Positive comment is analysed and stored")
def test_bdd_positive():
    pass


@scenario("sentiment.feature", "Negated praise reads as negative")
def test_bdd_negation():
    pass


@scenario("sentiment.feature", "Anonymous access is rejected")
def test_bdd_anon():
    pass


@given("an authenticated client")
def _auth(ctx, client):
    ctx["client"] = client


@given("an anonymous client")
def _anon(ctx, anon_client):
    ctx["client"] = anon_client


@when(parsers.parse('I analyze "{text}"'))
def _analyze(ctx, text):
    ctx["resp"] = ctx["client"].post("/api/sentiment/analyze", json={"text": text})


@then("the sentiment is positive")
def _pos(ctx):
    assert ctx["resp"].json()["sentiment"] == "positive"


@then("the sentiment is negative")
def _neg(ctx):
    assert ctx["resp"].json()["sentiment"] == "negative"


@then("the overview counts 1 comment")
def _count(ctx):
    assert ctx["client"].get("/api/analytics/overview").json()["total_comments"] == 1


@then("the response is 401")
def _r401(ctx):
    assert ctx["resp"].status_code == 401


@pytest.fixture
def ctx():
    return {}
