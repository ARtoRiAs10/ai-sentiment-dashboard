# Security policy

Report privately via GitHub Security Advisories; no public issues for
unpatched vulnerabilities.

## Posture
- **Auth:** single shared API key (`X-API-Key`), constant-time compared.
  In production the backend refuses to start without a ≥32-char key.
  The Next.js proxy route injects it server-side from env — the key is
  never sent to browsers. There are no per-user accounts/roles yet: anyone
  holding the key can analyze and read everything. Treat it as a secret.
- **LLM quota protection:** rate limiting (120/min global, 30/min analysis)
  exists largely to stop third parties burning your OpenRouter quota.
  Free-tier models rate-limit upstream too; failures degrade to the
  built-in heuristic instead of erroring.
- **LLM output risk:** model JSON is sanitised (enum/clamps) before storage;
  comment text is untrusted input to prompts — treat generated summaries as
  untrusted display text.
- **Data:** comments you analyze are stored in the configured database
  (SQLite locally, Postgres on Vercel+Neon). Don't send real users' private
  comments to a demo instance.
- Secrets: env-only (`API_KEY`, `OPENROUTER_API_KEY`); `.env` gitignored.
  Rotate anything ever committed. Full checklist: docs/owasp-checklist.md
