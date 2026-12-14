from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.security import require_api_key
from app.services.sentiment import sentiment_service
from app.utils.schemas import BatchCommentInput, CommentInput, CommentResponse

router = APIRouter(dependencies=[Depends(require_api_key)])


@router.post("/analyze", response_model=CommentResponse)
async def analyze_comment(
    comment: CommentInput,
    db: AsyncSession = Depends(get_db),
):
    """Analyze sentiment of a single comment and persist it."""
    result = await sentiment_service.analyze_and_store(db, comment)
    emotions = sentiment_service.parse_emotions(result)
    data = {
        "id": result.id,
        "text": result.text,
        "source": result.source,
        "author": result.author,
        "topic": result.topic,
        "sentiment": result.sentiment,
        "sentiment_score": result.sentiment_score,
        "confidence": result.confidence,
        "emotions": emotions,
        "created_at": result.created_at,
        "analyzed_at": result.analyzed_at,
    }
    return data


@router.post("/analyze/batch", response_model=list[CommentResponse])
async def analyze_batch(
    payload: BatchCommentInput,
    db: AsyncSession = Depends(get_db),
):
    """Analyze sentiment for a batch of comments (max 100)."""
    results = await sentiment_service.analyze_batch_and_store(db, payload.comments)
    return [
        {
            "id": r.id,
            "text": r.text,
            "source": r.source,
            "author": r.author,
            "topic": r.topic,
            "sentiment": r.sentiment,
            "sentiment_score": r.sentiment_score,
            "confidence": r.confidence,
            "emotions": sentiment_service.parse_emotions(r),
            "created_at": r.created_at,
            "analyzed_at": r.analyzed_at,
        }
        for r in results
    ]


@router.get("/recent", response_model=list[CommentResponse])
async def get_recent_comments(
    limit: int = Query(50, ge=1, le=200),
    topic: str | None = None,
    source: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    """Get recently analyzed comments."""
    comments = await sentiment_service.get_recent(db, limit=limit, topic=topic, source=source)
    return [
        {
            "id": c.id,
            "text": c.text,
            "source": c.source,
            "author": c.author,
            "topic": c.topic,
            "sentiment": c.sentiment,
            "sentiment_score": c.sentiment_score,
            "confidence": c.confidence,
            "emotions": sentiment_service.parse_emotions(c),
            "created_at": c.created_at,
            "analyzed_at": c.analyzed_at,
        }
        for c in comments
    ]
