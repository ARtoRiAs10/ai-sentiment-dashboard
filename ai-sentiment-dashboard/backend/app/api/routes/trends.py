from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.security import require_api_key
from app.services.trends import trend_service

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.post("/generate")
async def generate_trend(
    topic: str = Query(...),
    source: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Generate an AI-powered trend summary for a topic."""
    try:
        trend = await trend_service.generate_trend_summary(db, topic=topic, source=source)
        return {
            "id": trend.id,
            "topic": trend.topic,
            "summary": trend.summary,
            "keywords": trend_service.parse_keywords(trend),
            "sentiment_avg": trend.sentiment_avg,
            "positive_pct": trend.positive_pct,
            "negative_pct": trend.negative_pct,
            "neutral_pct": trend.neutral_pct,
            "comment_count": trend.comment_count,
            "source": trend.source,
            "created_at": trend.created_at,
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e)) from None


@router.get("/")
async def list_trends(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List all generated trend summaries."""
    trends = await trend_service.get_trends(db, limit=limit)
    return [
        {
            "id": t.id,
            "topic": t.topic,
            "summary": t.summary,
            "keywords": trend_service.parse_keywords(t),
            "sentiment_avg": t.sentiment_avg,
            "positive_pct": t.positive_pct,
            "negative_pct": t.negative_pct,
            "neutral_pct": t.neutral_pct,
            "comment_count": t.comment_count,
            "source": t.source,
            "created_at": t.created_at,
        }
        for t in trends
    ]
