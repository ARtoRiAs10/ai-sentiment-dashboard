import json
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.models.comment import Comment
from app.models.trend import Trend
from app.services.openrouter import openrouter_service


class TrendService:
    async def generate_trend_summary(
        self, db: AsyncSession, topic: str, source: Optional[str] = None
    ) -> Trend:
        q = select(Comment).where(Comment.topic == topic, Comment.sentiment.isnot(None))
        if source:
            q = q.where(Comment.source == source)
        result = await db.execute(q)
        comments = list(result.scalars().all())

        if not comments:
            raise ValueError(f"No analyzed comments found for topic: {topic}")

        texts = [c.text for c in comments]
        ai_result = await openrouter_service.summarize_trends(topic, texts)

        total = len(comments)
        pos = sum(1 for c in comments if c.sentiment == "positive")
        neg = sum(1 for c in comments if c.sentiment == "negative")
        neu = sum(1 for c in comments if c.sentiment == "neutral")
        avg_score = sum(c.sentiment_score or 0 for c in comments) / total

        trend = Trend(
            topic=topic,
            summary=ai_result.get("summary", ""),
            keywords=json.dumps(ai_result.get("keywords", [])),
            sentiment_avg=round(avg_score, 3),
            positive_pct=round(pos / total * 100, 1),
            negative_pct=round(neg / total * 100, 1),
            neutral_pct=round(neu / total * 100, 1),
            comment_count=total,
            source=source,
        )
        db.add(trend)
        await db.commit()
        await db.refresh(trend)
        return trend

    async def get_trends(self, db: AsyncSession, limit: int = 20) -> List[Trend]:
        result = await db.execute(
            select(Trend).order_by(desc(Trend.created_at)).limit(limit)
        )
        return list(result.scalars().all())

    def parse_keywords(self, trend: Trend) -> List[str]:
        try:
            return json.loads(trend.keywords) if trend.keywords else []
        except Exception:
            return []


trend_service = TrendService()
