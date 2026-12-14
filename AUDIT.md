# Audit — AI Sentiment Dashboard (production-grade upgrade, 2026-12-14)

## Detection
**Module A (web app) + Module B (backend API)**, LLM-powered (OpenRouter calls
in `backend/app/services/openrouter.py`). Next.js 14 frontend + FastAPI backend,
SQLite persistence, SSE live stream, Recharts UI. App code in
`ai-sentiment-dashboard/`; root held only a README (no license file, no CI).

**Assumptions:** free-tier deployment is a hard constraint (user instruction):
configuration targets **Vercel (frontend + Python backend)** with a free
Postgres (Neon/Supabase) for persistence — Streamlit is not applicable (the UI
is Next.js). License: **GNU GPL-3.0-or-later** per instruction (repo had none).

## Baseline (before, commit `2243b03`)
| Check | Result |
|---|---|
| Backend tests | **none exist**; app boots only with ad-hoc env |
| Frontend tests | none (no runner) |
| Heuristic accuracy (8 labeled, incl. negation) | 0.75 |
| Batch analyze (60, no LLM key) | 2592.7 ms (1 doomed LLM call + 60 sequential retries) |
| Single analyze (no LLM key) | 49.6 ms (~45 ms is the failed network call) |
| Default OpenRouter model | `meta-llama/llama-3.1-8b-instruct:free` — **no longer exists** upstream (verified against live model list) → LLM path always fell back |
| Frontend build config | rewrite hardcodes `localhost:8000`, ignores documented `NEXT_PUBLIC_API_URL` → deployed frontend broken |
| Vercel backend config | `vercel.json` pointed at nonexistent root `main.py` (entrypoint is `app/main.py`) |
| pip-audit / npm audit (prod) | multiple advisories (2024 pins; next 14.2.3) |
| License/CI/security docs | none |

## Findings and fixes
| # | Finding | Fix |
|---|---|---|
| 1 | No auth; public endpoints burn the owner's OpenRouter quota | API-key auth (prod fail-fast ≥32 chars) injected server-side by the Next proxy route; rate limiting (global 120/min, analyze 30/min) |
| 2 | Deployed frontend proxies to localhost (env var documented but unused) | `BACKEND_URL` env in `next.config`→ replaced by server-side proxy route `app/api/[...path]/route.ts` (also injects key, streams SSE through) |
| 3 | Vercel backend entrypoint nonexistent; legacy `builds/routes` config | Root `index.py` shim (`from app.main import app`), legacy vercel.json removed, `.python-version` |
| 4 | SQLite file DB incompatible with serverless persistence | Postgres-ready config (asyncpg normalisation, pool handling); Vercel `/tmp` rewrite for demo mode; Neon free DATABASE_URL documented as production path |
| 5 | Default LLM model id dead upstream | Default `openrouter/free` (verified live), any model switchable via env or `PUT /api/config/llm/model` |
| 6 | LLM JSON trusted blindly (bad types leak to API/DB) | `_clean_result` sanitisation: enum clamp, score/confidence clamps, emotions dict scrub |
| 7 | Batch: one giant prompt, then up to 100 sequential LLM retries | Chunked by `BATCH_SIZE` (was defined-but-unused), per-chunk heuristic fallback |
| 8 | No-key installs paid ~45 ms/request + 2.5 s/batch failing into the void | Short-circuit to heuristic when no key configured (−83% single, −97% batch measured) |
| 9 | Heuristic missed negation ("not good" → positive) | Negation-aware scoring + expanded lexicon; accuracy 0.75→1.0 on labeled set |
| 10 | `GET /recent` limit unbounded; blank text accepted; CORS `*` methods/headers + credentials | Query bounds (≤200), blank-text validator, narrowed CORS (no credentials, explicit headers) |
| 11 | Next 14.2.3 prod vulns (incl. critical Image-Optimizer advisory class) | Next 16 + React 19 upgrade; prod npm audit **0** (verified; no `next/image` usage) |
| 12 | `datetime.utcnow()` deprecated; class-based Pydantic config | UTC-aware now/ConfigDict |

## Not tested / honest limits
- **Not deployed by us:** no Vercel/Neon accounts available in the sandbox.
  Vercel config follows Vercel's current Python-runtime docs (entrypoint
  discovery + FastAPI preset, fetched during this upgrade); Docker builds
  verified via buildx check + local Compose config parse. First real deploy
  is the owner's smoke test (steps in docs/deployment.md).
- SSE on Vercel: function duration limits will cut long streams; the client
  EventSource auto-reconnects (degraded but functional). Polling fallback is UI-side future work.
- LLM quality with a real key unverified (tests mock/fallback); free models rate-limit (429 → heuristic fallback).
- SQLite→Postgres data migration for existing local DBs is manual (documented).

## Gates after
ruff **ok** | backend **35 passed** env-free (gate 80%, measured ~85%) |
frontend **4 passed** + build ok + `tsc` ok | pip-audit **clean** |
npm prod audit **0** | bandit **clean** | heuristic accuracy **1.0** |
batch-60 **77.8 ms** (was 2592.7 ms, no-key path)
