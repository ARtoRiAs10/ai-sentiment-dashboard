"""Seed a deployed instance with sample comments (via its HTTP API).

Usage:
  API_BASE_URL=https://<your-backend> API_KEY=<key> python scripts/seed_demo.py
Without API_BASE_URL it talks to a local server on :8000. Uses the
heuristic path when no OpenRouter key is configured server-side.
"""

import os
import sys

import httpx

BASE = os.environ.get("API_BASE_URL", "http://localhost:8000").rstrip("/")
HEADERS = {}
if os.environ.get("API_KEY"):
    HEADERS["x-api-key"] = os.environ["API_KEY"]

SAMPLES = [
    {
        "text": "I absolutely love this product, wonderful quality!",
        "source": "twitter",
        "topic": "gadgets",
    },
    {
        "text": "Terrible service, very disappointed with the delays.",
        "source": "reddit",
        "topic": "gadgets",
    },
    {
        "text": "Great build quality and fast shipping, happy customer.",
        "source": "youtube",
        "topic": "gadgets",
    },
    {
        "text": "The meeting notes are attached for review tomorrow.",
        "source": "news",
        "topic": "general",
    },
    {
        "text": "Awful experience, worst support I have ever dealt with.",
        "source": "twitter",
        "topic": "support",
    },
    {
        "text": "Excellent product, exceeds expectations in every way.",
        "source": "reddit",
        "topic": "gadgets",
    },
]


def main() -> int:
    with httpx.Client(base_url=BASE, headers=HEADERS, timeout=60) as client:
        health = client.get("/health")
        health.raise_for_status()
        resp = client.post("/api/sentiment/analyze/batch", json={"comments": SAMPLES})
        resp.raise_for_status()
        print(f"seeded {len(resp.json())} comments at {BASE}")
        trend = client.post("/api/trends/generate", params={"topic": "gadgets"})
        print(f"trend summary: HTTP {trend.status_code}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
