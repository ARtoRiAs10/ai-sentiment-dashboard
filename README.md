# 🧠 AI Sentiment Dashboard

Real-time sentiment analysis and trend detection for social media / comments.
**Next.js + FastAPI + OpenRouter**, with an offline heuristic fallback so the
whole stack runs with zero keys.

> Production-grade upgraded (branch `production-grade-upgrade`): API-key auth
> + rate limiting, a server-side API proxy (keys never reach the browser),
> fixed Vercel deployment (frontend + Python backend, free tiers), Postgres-
> ready config, and a 39-test TDD/BDD suite. License: **GNU GPL-3.0-or-later**.
> Audit: [AUDIT.md](AUDIT.md) · Benchmarks: [BENCHMARKS.md](BENCHMARKS.md).

## Features
- Single & batch analysis (≤100 comments, chunked LLM calls)
- Real-time SSE stream (auto-reconnecting)
- Emotion detection (joy, anger, sadness, fear, surprise, disgust)
- Source tracking (Twitter, Reddit, YouTube, News, Custom)
- AI trend summaries with keywords (runtime-switchable OpenRouter model)
- 4 interactive charts (Recharts) · tabbed UI (Overview / Analyze / Trends)

## Quick start (local)

```bash
cd ai-sentiment-dashboard/backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # optional locally (heuristic mode works keyless)
uvicorn app.main:app --port 8000

# in another terminal:
cd ../frontend && npm ci && npm run dev   # http://localhost:3000
# or everything via Docker:
cd .. && docker compose up --build
```

## Deploy — free tier (Vercel)

The intended free deployment is **two Vercel projects** (same repo):
frontend (`ai-sentiment-dashboard/frontend/`, Next.js) and backend
(`ai-sentiment-dashboard/backend/`, Python/FastAPI entrypoint `index.py`),
with a **Neon free Postgres** `DATABASE_URL` for persistence. Full
step-by-step, env tables, seed script, and caveats (SSE duration limits,
`/tmp` demo mode): **[docs/deployment.md](docs/deployment.md)**.
Streamlit is not applicable (the UI is Next.js); a single-VM Compose
deploy also works.

## Tests & benchmarks

```bash
cd ai-sentiment-dashboard/backend && pip install -r requirements-dev.txt
ruff check . && python -m pytest -q --cov=app
cd ../frontend && npm ci && npm test && npm run build
cd .. && python benchmarks/bench.py --repeat 5
```

## Benchmark results (before → after)

| Metric | Before | After |
|---|---|---|
| Heuristic accuracy (labeled, incl. negation) | 0.75 | **1.00** |
| Single analyze latency | 49.6 ms | **8.2 ms** (−83%) |
| Batch analyze ×60 | 2592.7 ms | **77.8 ms** (−97%) |
| Tests | 0 | **39 passed** (35 backend + 4 frontend) |
| Production npm vulnerabilities | highs/critical | **0** (Next 16) |
| pip-audit | advisories | **clean** |

## What improved (X improved Y by doing Z)

| X (before) | Improved Y (after) | By doing Z |
|---|---|---|
| No tests existed | 39 passing tests (backend TDD/BDD + frontend Vitest), ~85% coverage | Hermetic SQLite/TestClient suites, proxy-route tests, CI gates |
| Batch of 60 took 2.6 s keyless (doomed LLM retry ×60) | 78 ms (−97%) | Chunked batches (10) with per-chunk fallback + no-key short-circuit |
| "not good" classified positive (75% heuristic accuracy) | Negation-aware scoring (100% on labeled set) | Negation flipping in the heuristic + expanded lexicon |
| Default OpenRouter model id dead upstream → LLM always failed | `openrouter/free` default, any model switchable at runtime | Live-model-list verification + `PUT /api/config/llm/model` |
| Deployed frontend proxied to `localhost:8000` (hardcoded rewrite) | Server-side proxy honours `BACKEND_URL`, injects API key | Next route handler `app/api/[...path]/route.ts`, rewrites removed |
| Vercel backend pointed at nonexistent `main.py`; SQLite on read-only FS | Working Vercel Python entrypoint + Postgres-ready config (`/tmp` demo fallback) | `index.py` shim, legacy vercel.json removed, asyncpg normalisation |
| Unauthenticated endpoints could burn the owner's LLM quota | API-key auth (prod fail-fast) + rate limits (120/30 per min) | `app/security.py` key check + counting middleware, proxy injection |
| Next 14.2.3 with high/critical prod advisories | 0 production vulnerabilities (Next 16/React 19) | Major framework upgrade, verified build + tests |

## Security (OWASP)

Checklist: [docs/owasp-checklist.md](docs/owasp-checklist.md). Highlights:
server-side-only API key (never shipped to browsers), constant-time key
compare, rate limits protecting LLM quota, LLM JSON sanitisation (clamped
scores/emotions), bounded pagination/inputs, CORS allowlist without
credentials. Reporting: [SECURITY.md](SECURITY.md).

## Docs
[AUDIT.md](AUDIT.md) · [BENCHMARKS.md](BENCHMARKS.md) · [docs/deployment.md](docs/deployment.md) · [docs/owasp-checklist.md](docs/owasp-checklist.md) · [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md)

License: GNU GPL-3.0-or-later (see [LICENSE](LICENSE)).
