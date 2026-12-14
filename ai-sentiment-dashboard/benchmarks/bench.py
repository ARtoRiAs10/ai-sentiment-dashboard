"""Latency + heuristic-quality benchmarks (in-process TestClient, temp SQLite).

Env is pinned BEFORE importing the app: no OpenRouter key (heuristic path),
throwaway DB file. Run: python benchmarks/bench.py --repeat 5 --json out.json
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import tempfile
import time

_TMPDB = os.path.join(tempfile.mkdtemp(prefix="sent-bench-"), "bench.db")
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{_TMPDB}"
os.environ["OPENROUTER_API_KEY"] = ""
os.environ["API_KEY"] = "bench-api-key-that-is-at-least-32-chars"
os.environ["RATE_LIMIT_ENABLED"] = "false"
sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
)

LABELED = [
    ("I love this, absolutely wonderful experience", "positive"),
    ("great quality and excellent service, very happy", "positive"),
    ("terrible experience, awful and disappointing", "negative"),
    ("I hate this bad product, worst purchase ever", "negative"),
    ("the meeting is scheduled for tomorrow at noon", "neutral"),
    ("please review the attached document when you can", "neutral"),
    ("this is not good at all", "negative"),
    ("not bad, actually pretty decent", "positive"),
]
SEED = [
    "I absolutely love this product, wonderful quality!",
    "Terrible service, I am very disappointed and angry.",
    "The report will be ready tomorrow morning.",
    "Excellent work, great communication and fast delivery.",
    "Awful experience, worst thing ever happened to me.",
    "Meeting notes have been uploaded to the drive for review.",
] * 10


def _timeit(fn, repeat):
    samples = []
    result = None
    for _ in range(repeat):
        t0 = time.perf_counter()
        result = fn()
        samples.append(time.perf_counter() - t0)
    return {
        "mean_s": round(statistics.mean(samples), 5),
        "min_s": round(min(samples), 5),
        "samples_s": [round(s, 5) for s in samples],
        "result": result,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeat", type=int, default=5)
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    from fastapi.testclient import TestClient

    from app.main import app

    out: dict = {"repeat": args.repeat}
    with TestClient(
        app, headers={"x-api-key": os.environ["API_KEY"]}, raise_server_exceptions=False
    ) as c:
        correct = 0
        for text, expected in LABELED:
            r = c.post("/api/sentiment/analyze", json={"text": text, "source": "custom"})
            if r.status_code == 200 and r.json().get("sentiment") == expected:
                correct += 1
        out["heuristic_accuracy"] = round(correct / len(LABELED), 3)
        out["labeled_n"] = len(LABELED)

        out["health"] = _timeit(lambda: c.get("/health").status_code, args.repeat)
        out["analyze_single"] = _timeit(
            lambda: (
                c.post(
                    "/api/sentiment/analyze", json={"text": "I love this wonderful product"}
                ).status_code
            ),
            args.repeat,
        )
        batch = [{"text": t, "source": "custom"} for t in SEED]
        out["analyze_batch_60"] = _timeit(
            lambda: c.post("/api/sentiment/analyze/batch", json={"comments": batch}).status_code,
            args.repeat,
        )
        out["overview"] = _timeit(lambda: c.get("/api/analytics/overview").status_code, args.repeat)
        out["recent_50"] = _timeit(
            lambda: c.get("/api/sentiment/recent?limit=50").status_code, args.repeat
        )
    print(json.dumps(out, indent=2))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
