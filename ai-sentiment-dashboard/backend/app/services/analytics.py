import json
from datetime import UTC, datetime, timedelta
from typing import Any

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.comment import Comment


class AnalyticsService:
    async def get_overview(self, db: AsyncSession, topic: str | None = None) -> dict[str, Any]:
        q = select(Comment).where(Comment.sentiment.isnot(None))
        if topic:
            q = q.where(Comment.topic == topic)

        result = await db.execute(q)
        comments = list(result.scalars().all())

        if not comments:
            return {
                "total_comments": 0,
                "positive_count": 0,
                "negative_count": 0,
                "neutral_count": 0,
                "positive_pct": 0.0,
                "negative_pct": 0.0,
                "neutral_pct": 0.0,
                "avg_sentiment_score": 0.0,
                "avg_confidence": 0.0,
            }

        total = len(comments)
        pos = sum(1 for c in comments if c.sentiment == "positive")
        neg = sum(1 for c in comments if c.sentiment == "negative")
        neu = sum(1 for c in comments if c.sentiment == "neutral")
        avg_score = sum(c.sentiment_score or 0 for c in comments) / total
        avg_conf = sum(c.confidence or 0 for c in comments) / total

        return {
            "total_comments": total,
            "positive_count": pos,
            "negative_count": neg,
            "neutral_count": neu,
            "positive_pct": round(pos / total * 100, 1),
            "negative_pct": round(neg / total * 100, 1),
            "neutral_pct": round(neu / total * 100, 1),
            "avg_sentiment_score": round(avg_score, 3),
            "avg_confidence": round(avg_conf, 3),
        }

    async def get_time_series(
        self, db: AsyncSession, hours: int = 24, topic: str | None = None
    ) -> list[dict[str, Any]]:
        since = datetime.now(UTC).replace(tzinfo=None) - timedelta(hours=hours)
        q = select(Comment).where(Comment.created_at >= since, Comment.sentiment.isnot(None))
        if topic:
            q = q.where(Comment.topic == topic)
        q = q.order_by(Comment.created_at)

        result = await db.execute(q)
        comments = list(result.scalars().all())

        # bucket by hour
        buckets: dict[str, dict] = {}
        for c in comments:
            hour_key = c.created_at.strftime("%Y-%m-%dT%H:00:00")
            if hour_key not in buckets:
                buckets[hour_key] = {"positive": 0, "negative": 0, "neutral": 0, "scores": []}
            buckets[hour_key][c.sentiment] += 1
            if c.sentiment_score is not None:
                buckets[hour_key]["scores"].append(c.sentiment_score)

        series = []
        for ts, b in sorted(buckets.items()):
            avg_s = sum(b["scores"]) / len(b["scores"]) if b["scores"] else 0.0
            series.append(
                {
                    "timestamp": ts,
                    "positive": b["positive"],
                    "negative": b["negative"],
                    "neutral": b["neutral"],
                    "avg_score": round(avg_s, 3),
                }
            )
        return series

    async def get_source_breakdown(self, db: AsyncSession) -> list[dict[str, Any]]:
        result = await db.execute(
            select(Comment.source, Comment.sentiment, func.count(Comment.id).label("count"))
            .where(Comment.sentiment.isnot(None))
            .group_by(Comment.source, Comment.sentiment)
        )
        rows = result.all()

        breakdown: dict[str, dict] = {}
        for source, sentiment, count in rows:
            if source not in breakdown:
                breakdown[source] = {
                    "source": source,
                    "positive": 0,
                    "negative": 0,
                    "neutral": 0,
                    "total": 0,
                }
            breakdown[source][sentiment] = count
            breakdown[source]["total"] += count

        return list(breakdown.values())

    async def get_emotion_distribution(self, db: AsyncSession) -> dict[str, float]:
        result = await db.execute(select(Comment.emotions).where(Comment.emotions.isnot(None)))
        rows = result.scalars().all()

        totals: dict[str, float] = {}
        count = 0
        for row in rows:
            try:
                emotions = json.loads(row)
                for k, v in emotions.items():
                    totals[k] = totals.get(k, 0) + float(v)
                count += 1
            except Exception:  # noqa: S112 - malformed stored emotions JSON: skip row
                continue

        if count == 0:
            return {}
        return {k: round(v / count, 3) for k, v in totals.items()}

    async def get_top_topics(self, db: AsyncSession, limit: int = 10) -> list[dict[str, Any]]:
        result = await db.execute(
            select(
                Comment.topic,
                func.count(Comment.id).label("count"),
                func.avg(Comment.sentiment_score).label("avg_score"),
            )
            .where(Comment.topic.isnot(None))
            .group_by(Comment.topic)
            .order_by(desc("count"))
            .limit(limit)
        )
        return [
            {"topic": r.topic, "count": r.count, "avg_score": round(float(r.avg_score or 0), 3)}
            for r in result.all()
        ]


analytics_service = AnalyticsService()
