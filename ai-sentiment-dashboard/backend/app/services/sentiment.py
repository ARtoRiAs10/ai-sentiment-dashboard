import json
from datetime import UTC, datetime

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.comment import Comment
from app.services.openrouter import openrouter_service
from app.utils.schemas import CommentInput


class SentimentService:
    async def analyze_and_store(self, db: AsyncSession, comment_input: CommentInput) -> Comment:
        result = await openrouter_service.analyze_sentiment(comment_input.text)

        comment = Comment(
            text=comment_input.text,
            source=comment_input.source,
            author=comment_input.author,
            topic=comment_input.topic,
            sentiment=result["sentiment"],
            sentiment_score=result["score"],
            confidence=result["confidence"],
            emotions=json.dumps(result.get("emotions", {})),
            analyzed_at=datetime.now(UTC).replace(tzinfo=None),
        )
        db.add(comment)
        await db.commit()
        await db.refresh(comment)
        return comment

    async def analyze_batch_and_store(
        self, db: AsyncSession, comments_input: list[CommentInput]
    ) -> list[Comment]:
        texts = [c.text for c in comments_input]
        results = await openrouter_service.analyze_batch(texts)

        stored = []
        for inp, res in zip(comments_input, results, strict=True):
            comment = Comment(
                text=inp.text,
                source=inp.source,
                author=inp.author,
                topic=inp.topic,
                sentiment=res["sentiment"],
                sentiment_score=res["score"],
                confidence=res["confidence"],
                emotions=json.dumps(res.get("emotions", {})),
                analyzed_at=datetime.now(UTC).replace(tzinfo=None),
            )
            db.add(comment)
            stored.append(comment)

        await db.commit()
        for c in stored:
            await db.refresh(c)
        return stored

    async def get_recent(
        self, db: AsyncSession, limit: int = 50, topic: str | None = None, source: str | None = None
    ) -> list[Comment]:
        q = select(Comment).order_by(desc(Comment.created_at)).limit(limit)
        if topic:
            q = q.where(Comment.topic == topic)
        if source:
            q = q.where(Comment.source == source)
        result = await db.execute(q)
        return list(result.scalars().all())

    def parse_emotions(self, comment: Comment) -> dict:
        try:
            return json.loads(comment.emotions) if comment.emotions else {}
        except Exception:
            return {}


sentiment_service = SentimentService()
