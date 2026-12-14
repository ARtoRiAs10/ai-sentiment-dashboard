"""AI Sentiment Dashboard — Streamlit playground (free Streamlit Cloud demo).

Modes:
- Demo (default): local heuristic sentiment in-session, sample data.
- Live: set API_BASE_URL to a deployed backend and enter its API key in
  the sidebar; calls go to the real FastAPI services.

Run: streamlit run streamlit_app.py
"""
import os
import re

import httpx
import streamlit as st

API_BASE_URL = os.environ.get("API_BASE_URL", "").rstrip("/")

st.set_page_config(page_title="AI Sentiment Dashboard", layout="wide")
st.title("🧠 AI Sentiment Dashboard — Playground")
st.caption(
    "Demo mode uses a local heuristic; set API_BASE_URL (sidebar key) for live LLM analysis."
)

POS_WORDS = {"good", "great", "excellent", "amazing", "love", "loved", "wonderful",
             "best", "happy", "awesome", "perfect", "brilliant", "fantastic", "satisfied"}
NEG_WORDS = {"bad", "terrible", "awful", "hate", "hated", "worst", "horrible",
             "poor", "disappointing", "angry", "sad", "broken", "failed", "useless"}
NEGATIONS = {"not", "no", "never", "isn't", "don't", "didn't", "can't", "won't", "hardly"}


def heuristic(text: str) -> str:
    pos = neg = 0
    flip = False
    for w in re.findall(r"[a-z']+", text.lower()):
        if w in NEGATIONS:
            flip = True
            continue
        if w in POS_WORDS:
            neg, pos = (neg + 1, pos) if flip else (neg, pos + 1)
        elif w in NEG_WORDS:
            pos, neg = (pos + 1, neg) if flip else (pos, neg + 1)
        flip = False
    return "positive" if pos > neg else "negative" if neg > pos else "neutral"


api_key = st.sidebar.text_input("API key (live mode only)", type="password")
live = bool(API_BASE_URL)
if not live:
    st.info("Demo mode — local heuristic, in-session history only.")

if "history" not in st.session_state:
    st.session_state.history = []


def analyze(text: str) -> str:
    if live:
        try:
            resp = httpx.post(
                f"{API_BASE_URL}/api/sentiment/analyze",
                json={"text": text, "source": "custom"},
                headers={"x-api-key": api_key} if api_key else {},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()["sentiment"]
        except Exception as exc:  # noqa: BLE001 - fall back to demo heuristic
            st.warning(f"Live API failed ({exc}); using demo heuristic.")
    return heuristic(text)


tab_one, tab_batch, tab_hist = st.tabs(["Analyze", "Batch", "History"])
with tab_one:
    text = st.text_area("Comment text", "I absolutely love this wonderful product!")
    if st.button("Analyze"):
        label = analyze(text)
        st.session_state.history.append({"text": text, "sentiment": label})
        st.success(f"Sentiment: **{label}**")
with tab_batch:
    blob = st.text_area("One comment per line", "great love wonderful\nhate this awful thing\nmeeting at noon")
    if st.button("Analyze batch"):
        for line in [ln.strip() for ln in blob.splitlines() if ln.strip()]:
            st.session_state.history.append({"text": line, "sentiment": analyze(line)})
        st.rerun()
with tab_hist:
    if st.session_state.history:
        st.dataframe(st.session_state.history, width="stretch")
        counts = {}
        for h in st.session_state.history:
            counts[h["sentiment"]] = counts.get(h["sentiment"], 0) + 1
        st.metric("Comments analyzed (session)", len(st.session_state.history))
        st.write(counts)
    else:
        st.write("No comments analyzed yet this session.")
