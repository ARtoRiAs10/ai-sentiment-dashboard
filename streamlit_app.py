"""Streamlit Cloud entrypoint (repo root).

Streamlit Cloud's URL scanner looks for streamlit_app.py at the repo
ROOT. The actual playground lives in ai-sentiment-dashboard/; this
shim simply executes it.
"""
import os
import runpy

_target = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "ai-sentiment-dashboard",
    "streamlit_app.py",
)
runpy.run_path(_target, run_name="__main__")
