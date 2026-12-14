import os
import sqlite3
import tempfile

# Hermetic env BEFORE app imports: temp SQLite, no real LLM calls (heuristic
# path), auth enforced with a test key, rate limiting off except dedicated tests.
_TMPDIR = tempfile.mkdtemp(prefix="sent-test-")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TMPDIR}/test.db"
os.environ["API_KEY"] = "test-api-key-that-is-at-least-32-chars"
os.environ["RATE_LIMIT_ENABLED"] = "false"
os.environ["OPENROUTER_API_KEY"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

TEST_KEY = os.environ["API_KEY"]
_DB_PATH = os.path.join(_TMPDIR, "test.db")


@pytest.fixture(scope="session")
def client():
    with TestClient(app, headers={"X-API-Key": TEST_KEY}, raise_server_exceptions=False) as c:
        yield c


@pytest.fixture()
def anon_client(client):  # depends on session client so lifespan DB exists
    return TestClient(app, raise_server_exceptions=False)


@pytest.fixture(autouse=True)
def reset_db():
    yield
    try:
        conn = sqlite3.connect(_DB_PATH)
        for table in ("comments", "trends"):
            conn.execute(f"DELETE FROM {table}")  # noqa: S608 - table from fixed const tuple
        conn.commit()
        conn.close()
    except sqlite3.Error:
        pass
