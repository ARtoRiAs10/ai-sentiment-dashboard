import json
import re
from typing import Any

import httpx

from app.core.config import settings


class OpenRouterService:
    def __init__(self):
        self.base_url = settings.OPENROUTER_BASE_URL
        self.api_key = settings.OPENROUTER_API_KEY
        self.model = settings.OPENROUTER_MODEL
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "AI Sentiment Dashboard",
        }

    async def _chat(self, messages: list[dict], max_tokens: int = 500) -> str:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": self.model,
                    "messages": messages,
                    "max_tokens": max_tokens,
                    "temperature": 0.3,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"].strip()

    def set_model(self, model: str) -> None:
        self.model = model

    @staticmethod
    def _clean_emotions(raw: Any) -> dict[str, float]:
        if not isinstance(raw, dict):
            return {}
        out: dict[str, float] = {}
        for k, v in raw.items():
            try:
                out[str(k)] = max(0.0, float(v))
            except (TypeError, ValueError):
                continue
        return out

    @classmethod
    def _clean_result(cls, r: Any) -> dict[str, Any]:
        if not isinstance(r, dict):
            r = {}
        sentiment = r.get("sentiment")
        if sentiment not in ("positive", "negative", "neutral"):
            sentiment = "neutral"
        try:
            score = max(-1.0, min(1.0, float(r.get("score", 0.0))))
        except (TypeError, ValueError):
            score = 0.0
        try:
            confidence = max(0.0, min(1.0, float(r.get("confidence", 0.5))))
        except (TypeError, ValueError):
            confidence = 0.5
        return {
            "sentiment": sentiment,
            "score": score,
            "confidence": confidence,
            "emotions": cls._clean_emotions(r.get("emotions")),
        }

    async def analyze_sentiment(self, text: str) -> dict[str, Any]:
        if not self.api_key:
            # No LLM configured: skip the doomed network call entirely
            # (measured ~45 ms/request of pure failure latency).
            return self._heuristic_sentiment(text)
        prompt = f"""Analyze the sentiment of this text. Return ONLY a JSON object with no markdown.

Text: "{text}"

Return exactly:
{{"sentiment": "positive"|"negative"|"neutral",
  "score": <float -1.0 to 1.0>, "confidence": <float 0.0 to 1.0>,
  "emotions": {{"joy": 0.0, "anger": 0.0, "sadness": 0.0,
                "fear": 0.0, "surprise": 0.0, "disgust": 0.0}}}}"""

        try:
            raw = await self._chat([{"role": "user", "content": prompt}], max_tokens=200)
            # Strip any markdown code fences
            raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
            return self._clean_result(json.loads(raw))
        except Exception:
            # Fallback: keyword-based heuristic
            return self._heuristic_sentiment(text)

    async def analyze_batch(self, texts: list[str]) -> list[dict[str, Any]]:
        """LLM calls in chunks of BATCH_SIZE; per-chunk heuristic fallback.

        Previously one giant prompt (100 texts) and, on any mismatch, a
        one-by-one LLM fallback (up to 100 sequential calls).
        """
        results: list[dict[str, Any]] = []
        size = max(settings.BATCH_SIZE, 1)
        for i in range(0, len(texts), size):
            chunk = texts[i : i + size]
            numbered = "\n".join(f"{j + 1}. {t}" for j, t in enumerate(chunk))
            prompt = f"""Analyze sentiment for each numbered text.
Return ONLY a JSON array (no markdown).

Texts:
{numbered}

Return a JSON array of {len(chunk)} objects, each:
{{"sentiment": "positive"|"negative"|"neutral", "score": <-1.0 to 1.0>,
  "confidence": <0.0 to 1.0>,
  "emotions": {{"joy":0,"anger":0,"sadness":0,"fear":0,"surprise":0,"disgust":0}}}}"""
            if not self.api_key:
                results.extend(self._heuristic_sentiment(t) for t in chunk)
                continue
            try:
                raw = await self._chat([{"role": "user", "content": prompt}], max_tokens=1500)
                raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
                parsed = json.loads(raw)
                if isinstance(parsed, list) and len(parsed) == len(chunk):
                    results.extend(self._clean_result(r) for r in parsed)
                    continue
            except Exception:  # noqa: S110 - per-chunk fallback below
                pass
            results.extend(self._heuristic_sentiment(t) for t in chunk)
        return results

    async def summarize_trends(self, topic: str, comments: list[str]) -> dict[str, Any]:
        sample = comments[:30]
        comments_text = "\n".join(f"- {c}" for c in sample)
        prompt = f"""You are a trend analyst. Analyze these comments about "{topic}".

Comments:
{comments_text}

Return ONLY a JSON object (no markdown):
{{"summary": "<2-3 sentence summary of main themes and sentiment>",
  "keywords": ["keyword1","keyword2","keyword3","keyword4","keyword5"],
  "key_insights": ["insight1","insight2","insight3"]}}"""

        try:
            raw = await self._chat([{"role": "user", "content": prompt}], max_tokens=400)
            raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
            result = json.loads(raw)
            return {
                "summary": result.get("summary", ""),
                "keywords": result.get("keywords", []),
                "key_insights": result.get("key_insights", []),
            }
        except Exception:
            return {
                "summary": f"Analysis of {len(comments)} comments about {topic}.",
                "keywords": [],
                "key_insights": [],
            }

    def _heuristic_sentiment(self, text: str) -> dict[str, Any]:
        positive_words = {
            "good",
            "great",
            "excellent",
            "amazing",
            "love",
            "loved",
            "wonderful",
            "best",
            "happy",
            "awesome",
            "perfect",
            "brilliant",
            "fantastic",
            "satisfied",
            "enjoy",
            "enjoyed",
            "decent",
            "impressive",
        }
        negative_words = {
            "bad",
            "terrible",
            "awful",
            "hate",
            "hated",
            "worst",
            "horrible",
            "poor",
            "disappointing",
            "angry",
            "sad",
            "broken",
            "failed",
            "waste",
            "scam",
            "boring",
            "useless",
        }
        negations = {
            "not",
            "no",
            "never",
            "isnt",
            "isn't",
            "dont",
            "don't",
            "didnt",
            "didn't",
            "cant",
            "can't",
            "wont",
            "won't",
            "hardly",
            "barely",
        }
        words = re.findall(r"[a-z']+", text.lower())
        pos = neg = 0
        negate_next = False
        for w in words:
            if w in negations:
                negate_next = True
                continue
            if w in positive_words:
                if negate_next:
                    neg += 1
                else:
                    pos += 1
            elif w in negative_words:
                if negate_next:
                    pos += 1
                else:
                    neg += 1
            negate_next = False
        if pos > neg:
            return {"sentiment": "positive", "score": 0.5, "confidence": 0.4, "emotions": {}}
        elif neg > pos:
            return {"sentiment": "negative", "score": -0.5, "confidence": 0.4, "emotions": {}}
        return {"sentiment": "neutral", "score": 0.0, "confidence": 0.4, "emotions": {}}


openrouter_service = OpenRouterService()
