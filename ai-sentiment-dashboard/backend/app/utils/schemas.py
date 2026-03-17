from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class SentimentLabel(str, Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class SourcePlatform(str, Enum):
    TWITTER = "twitter"
    REDDIT = "reddit"
    YOUTUBE = "youtube"
    NEWS = "news"
    CUSTOM = "custom"


# ── Request Schemas ──────────────────────────────────────────
class CommentInput(BaseModel):
    text: str = Field(..., min_length=1, max_length=5000)
    source: SourcePlatform = SourcePlatform.CUSTOM
    author: Optional[str] = None
    topic: Optional[str] = None


class BatchCommentInput(BaseModel):
    comments: List[CommentInput] = Field(..., max_length=100)


# ── Response Schemas ─────────────────────────────────────────
class SentimentResult(BaseModel):
    sentiment: SentimentLabel
    score: float = Field(..., ge=-1.0, le=1.0)
    confidence: float = Field(..., ge=0.0, le=1.0)
    emotions: Dict[str, float] = {}


class CommentResponse(BaseModel):
    id: int
    text: str
    source: str
    author: Optional[str]
    topic: Optional[str]
    sentiment: Optional[str]
    sentiment_score: Optional[float]
    confidence: Optional[float]
    emotions: Optional[Dict[str, float]]
    created_at: datetime
    analyzed_at: Optional[datetime]

    class Config:
        from_attributes = True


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
    summary: Optional[str]
    keywords: Optional[List[str]]
    sentiment_avg: Optional[float]
    positive_pct: Optional[float]
    negative_pct: Optional[float]
    neutral_pct: Optional[float]
    comment_count: int
    source: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class TrendSummaryRequest(BaseModel):
    topic: str
    comments: List[str] = Field(..., max_length=50)


class StreamEvent(BaseModel):
    event_type: str
    data: Dict[str, Any]
    timestamp: datetime = Field(default_factory=datetime.utcnow)
