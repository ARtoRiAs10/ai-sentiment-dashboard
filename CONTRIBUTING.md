# Contributing

```bash
cd ai-sentiment-dashboard/backend
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11–3.12
pip install -r requirements-dev.txt
ruff check . && ruff format --check app tests
python -m pytest -q --cov=app        # hermetic (temp SQLite, no LLM calls)

cd ../frontend && npm ci && npm test && npm run build
```

Conventions: conventional commits; new endpoints need API tests (+ BDD
scenario when user-visible); never call the LLM in tests (mock transport or
heuristic path); server-only secrets stay server-side (no `NEXT_PUBLIC_`
for keys); validate/clamp anything the LLM returns before persisting it.
