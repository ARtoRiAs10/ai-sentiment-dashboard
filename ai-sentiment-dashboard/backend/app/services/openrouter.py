import httpx
import json
import re
from typing import List, Dict, Any, Optional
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

    async def _chat(self, messages: List[Dict], max_tokens: int = 500) -> str:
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

    async def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        prompt = f"""Analyze the sentiment of this text. Return ONLY a JSON object with no markdown.

Text: "{text}"

Return exactly:
{{"sentiment": "positive"|"negative"|"neutral", "score": <float -1.0 to 1.0>, "confidence": <float 0.0 to 1.0>, "emotions": {{"joy": 0.0, "anger": 0.0, "sadness": 0.0, "fear": 0.0, "surprise": 0.0, "disgust": 0.0}}}}"""

        try:
            raw = await self._chat([{"role": "user", "content": prompt}], max_tokens=200)
            # Strip any markdown code fences
            raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
            result = json.loads(raw)
            return {
                "sentiment": result.get("sentiment", "neutral"),
                "score": float(result.get("score", 0.0)),
                "confidence": float(result.get("confidence", 0.5)),
                "emotions": result.get("emotions", {}),
            }
        except Exception:
            # Fallback: keyword-based heuristic
            return self._heuristic_sentiment(text)

    async def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        numbered = "\n".join(f"{i+1}. {t}" for i, t in enumerate(texts))
        prompt = f"""Analyze sentiment for each numbered text. Return ONLY a JSON array (no markdown).

Texts:
{numbered}

Return a JSON array of {len(texts)} objects, each:
{{"sentiment": "positive"|"negative"|"neutral", "score": <-1.0 to 1.0>, "confidence": <0.0 to 1.0>, "emotions": {{"joy":0,"anger":0,"sadness":0,"fear":0,"surprise":0,"disgust":0}}}}"""

        try:
            raw = await self._chat([{"role": "user", "content": prompt}], max_tokens=1500)
            raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
            results = json.loads(raw)
            if isinstance(results, list) and len(results) == len(texts):
                return [
                    {
                        "sentiment": r.get("sentiment", "neutral"),
                        "score": float(r.get("score", 0.0)),
                        "confidence": float(r.get("confidence", 0.5)),
                        "emotions": r.get("emotions", {}),
                    }
                    for r in results
                ]
        except Exception:
            pass
        # fallback: analyze one by one
        return [await self.analyze_sentiment(t) for t in texts]

    async def summarize_trends(self, topic: str, comments: List[str]) -> Dict[str, Any]:
        sample = comments[:30]
        comments_text = "\n".join(f"- {c}" for c in sample)
        prompt = f"""You are a trend analyst. Analyze these comments about "{topic}".

Comments:
{comments_text}

Return ONLY a JSON object (no markdown):
{{"summary": "<2-3 sentence summary of main themes and sentiment>", "keywords": ["keyword1","keyword2","keyword3","keyword4","keyword5"], "key_insights": ["insight1","insight2","insight3"]}}"""

        try:
            raw = await self._chat([{"role": "user", "content": prompt}], max_tokens=400)
            raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()
            result = json.loads(raw)
            return {
                "summary": result.get("summary", ""),
                "keywords": result.get("keywords", []),
                "key_insights": result.get("key_insights", []),
            }
        except Exception as e:
            return {
                "summary": f"Analysis of {len(comments)} comments about {topic}.",
                "keywords": [],
                "key_insights": [],
            }

    def _heuristic_sentiment(self, text: str) -> Dict[str, Any]:
        positive_words = {"good", "great", "excellent", "amazing", "love", "wonderful", "best", "happy", "awesome"}
        negative_words = {"bad", "terrible", "awful", "hate", "worst", "horrible", "poor", "disappointing"}
        words = set(text.lower().split())
        pos = len(words & positive_words)
        neg = len(words & negative_words)
        if pos > neg:
            return {"sentiment": "positive", "score": 0.5, "confidence": 0.4, "emotions": {}}
        elif neg > pos:
            return {"sentiment": "negative", "score": -0.5, "confidence": 0.4, "emotions": {}}
        return {"sentiment": "neutral", "score": 0.0, "confidence": 0.4, "emotions": {}}


openrouter_service = OpenRouterService()
