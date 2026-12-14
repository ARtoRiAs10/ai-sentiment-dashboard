# Changelog

## [Unreleased] — production-grade upgrade (branch `production-grade-upgrade`)
### Changed (breaking)
- **License: none → GNU GPL-3.0-or-later.**
- Next.js 14.2.3 → 16 + React 19; FastAPI stack upgraded to current tested pins;
  backend deps split into `requirements.txt` (runtime, +asyncpg) / `-dev.txt`.
- API now requires `X-API-Key` when `API_KEY` is set (production: required ≥32
  chars). Frontend injects it server-side via its proxy route — no client change.
- `next.config.js` rewrites removed; `/api/*` is served by
  `app/api/[...path]/route.ts` proxying to `BACKEND_URL`.
- Default OpenRouter model: dead `llama-3.1-8b-instruct:free` → `openrouter/free`.

### Fixed
- Heuristic negation ("not good" misclassified); batch latency (2.6s→78ms keyless)
  via chunking + no-key short-circuit; `/recent` unbounded limit; blank text.
- Vercel backend entrypoint (`index.py` shim; legacy vercel.json removed);
  SQLite-on-Vercel `/tmp` rewrite; Postgres URL → asyncpg normalisation.
- LLM JSON sanitisation (enum/score/confidence/emotions clamping).
- Deprecated utcnow/class-config; CORS narrowed (no credentials, explicit headers).

### Added
- 39 tests (35 backend unit/API/BDD + 4 frontend), coverage gates, CI
  (lint/test/frontend/security/docker), Dependabot, seed script, Docker/Compose.
- Runtime LLM model switching (`PUT /api/config/llm/model`).
