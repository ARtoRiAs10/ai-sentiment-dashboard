# Deployment — free tier (Vercel + Neon)

This project deploys **fully on free tiers**: Next.js frontend + FastAPI
backend on **Vercel**, Postgres on **Neon** (free). Streamlit is not
applicable (UI is Next.js). Below: the exact two-project setup, env tables,
and the demo-mode fallback if you skip Neon.

## How it fits together

```
Browser ──▶ Vercel project "sentiment-web" (Next.js, root: ai-sentiment-dashboard/frontend)
              └─ /api/[...path] proxy (server-side, injects X-API-Key)
                    └──▶ Vercel project "sentiment-api" (root: ai-sentiment-dashboard/backend)
                           FastAPI via index.py → app.main:app
                           └──▶ Neon Postgres (DATABASE_URL) · OpenRouter (optional)
```

## Backend project (Vercel)

1. Vercel → Add New Project → import this repo → **Root Directory:
   `ai-sentiment-dashboard/backend`**. Framework preset: detect FastAPI
   (entrypoint `index.py` re-exports `app`); Python 3.12 (`.python-version`).
2. Environment variables (Production):
   - `ENVIRONMENT=production`
   - `API_KEY` = `openssl rand -hex 32` output (≥32 chars, required)
   - `DATABASE_URL` = your Neon connection string
     (`postgresql://…?sslmode=require` — auto-normalised to asyncpg)
     *or leave the SQLite default for demo mode (see caveats)*
   - `OPENROUTER_API_KEY` (optional; unset = heuristic sentiment)
   - `OPENROUTER_MODEL` (optional; default `openrouter/free`)
   - `ALLOWED_ORIGINS` = your frontend's Vercel URL(s), e.g.
     `["https://<your-frontend>.vercel.app"]`
3. Deploy. Verify: `GET https://<backend>.vercel.app/health` → `{"status":"healthy"}`.
   Seed the demo: `API_BASE_URL=https://<backend> API_KEY=<key> python ai-sentiment-dashboard/scripts/seed_demo.py`

## Frontend project (Vercel)

1. Add New Project from the same repo → **Root Directory:
   `ai-sentiment-dashboard/frontend`** (Next.js preset).
2. Environment variables (Production, server-only — no `NEXT_PUBLIC_`):
   - `BACKEND_URL=https://<your-backend>.vercel.app`
   - `API_KEY` = **same value** as the backend's
3. Deploy. The `/api/*` route handler proxies to the backend and injects
   the key; browsers never see it. SSE (`/api/stream/live`) streams through
   the proxy; Vercel function duration limits may cut long streams —
   the client's EventSource auto-reconnects.

## Caveats (honest)

- **SQLite demo mode:** with no `DATABASE_URL`, Vercel's read-only FS forces
  SQLite onto `/tmp` (handled in config) — data resets between container
  lifecycles. Fine for a click-through demo; **use Neon for a durable one**.
- **SSE on serverless:** streams are cut at the platform's function-duration
  limit and reconnect (client handles this). Polling would be the robust
  alternative if this ever bothered users.
- **LLM quota:** with no `OPENROUTER_API_KEY`, analysis uses the local
  heuristic (fast, offline). With a free OpenRouter key, expect occasional
  upstream 429s — the API falls back to heuristics per chunk.
- **Costs:** Vercel Hobby + Neon free are $0 within quotas; exceeding them
  pauses/tiers rather than surprising bills on Hobby (check both dashboards).

## Local / VM alternative
`docker compose up --build` in `ai-sentiment-dashboard/` runs the same
topology on one host (SQLite on a volume, frontend :3000 proxying to
backend :8000).
