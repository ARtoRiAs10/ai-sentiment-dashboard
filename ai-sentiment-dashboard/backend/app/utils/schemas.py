from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, field_validator


class SentimentLabel(StrEnum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class SourcePlatform(StrEnum):
    TWITTER = "twitter"
    REDDIT = "reddit"
    YOUTUBE = "youtube"
    NEWS = "news"
    CUSTOM = "custom"


# ── Request Schemas ──────────────────────────────────────────
class CommentInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    source: SourcePlatform = SourcePlatform.CUSTOM
    author: str | None = Field(default=None, max_length=100)
    topic: str | None = Field(default=None, max_length=100)

    @field_validator("text")
    @classmethod
    def _text_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("text must not be blank")
        return v


class BatchCommentInput(BaseModel):
    comments: list[CommentInput] = Field(..., max_length=100)


# ── Response Schemas ─────────────────────────────────────────
class SentimentResult(BaseModel):
    sentiment: SentimentLabel
    score: float = Field(..., ge=-1.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    emotions: dict[str, float] = {}


class CommentResponse(BaseModel):
    id: int
    text: str
    source: str
    author: str | None
    topic: str | None
    sentiment: str | None
    sentiment_score: float | None
    confidence: float | None
    emotions: dict[str, float] | None
    created_at: datetime
    analyzed_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class AnalyticsOverview(BaseModel):
    total_comments: int
    positive_count: int
    negative_count: int
    neutral_count: int
    positive_pct: float
    negative_pct: float
    neutral_pct: float
    avg_sentiment_score: float
    avg_confidence: float


class SentimentTimeSeries(BaseModel):
    timestamp: str
    positive: int
    negative: int
    neutral: int
    avg_score: float


class TrendResponse(BaseModel):
    id: int
    topic: str
    summary: str | None
    keywords: list[str] | None
    sentiment_avg: float | None
    positive_pct: float | None
    negative_pct: float | None
    neutral_pct: float | None
    comment_count: int
    source: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TrendSummaryRequest(BaseModel):
    topic: str
    comments: list[str] = Field(..., max_length=50)


class StreamEvent(BaseModel):
    event_type: str
    data: dict[str, Any]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
