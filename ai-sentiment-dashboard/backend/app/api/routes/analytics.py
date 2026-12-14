from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.security import require_api_key
from app.services.analytics import analytics_service

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.get("/overview")
async def get_overview(
    topic: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get overall sentiment statistics."""
    return await analytics_service.get_overview(db, topic=topic)


@router.get("/timeseries")
async def get_time_series(
    hours: int = Query(24, ge=1, le=168),
    topic: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Get sentiment time series data."""
    return await analytics_service.get_time_series(db, hours=hours, topic=topic)


@router.get("/sources")
async def get_source_breakdown(db: AsyncSession = Depends(get_db)):
    """Get sentiment breakdown by source platform."""
    return await analytics_service.get_source_breakdown(db)


@router.get("/emotions")
async def get_emotion_distribution(db: AsyncSession = Depends(get_db)):
    """Get average emotion distribution across all comments."""
    return await analytics_service.get_emotion_distribution(db)


@router.get("/topics")
async def get_top_topics(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
):
    """Get top topics by comment volume."""
    return await analytics_service.get_top_topics(db, limit=limit)
