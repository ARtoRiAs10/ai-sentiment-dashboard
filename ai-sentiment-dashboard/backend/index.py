"""Vercel Python entrypoint (project root = backend/).

Modern Vercel auto-detects FastAPI from requirements.txt and loads the
`app` variable from an entrypoint file (index.py here). The legacy
vercel.json `@vercel/python` builds config pointed at a nonexistent
root main.py and has been removed. See docs/deployment.md.
"""
from app.main import app  # noqa: F401
