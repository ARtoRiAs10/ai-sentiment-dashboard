from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Enum
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class SentimentLabel(str, enum.Enum):
    POSITIVE = "positive"
    NEGATIVE = "negative"
    NEUTRAL = "neutral"


class SourcePlatform(str, enum.Enum):
    TWITTER = "twitter"
    REDDIT = "reddit"
    YOUTUBE = "youtube"
    NEWS = "news"
    CUSTOM = "custom"


class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    source = Column(String(50), default=SourcePlatform.CUSTOM)
    author = Column(String(100), nullable=True)
    topic = Column(String(100), nullable=True)

    sentiment = Column(String(20), nullable=True)
    sentiment_score = Column(Float, nullable=True)  # -1.0 to 1.0
    confidence = Column(Float, nullable=True)       # 0.0 to 1.0
    emotions = Column(Text, nullable=True)          # JSON string

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    analyzed_at = Column(DateTime(timezone=True), nullable=True)
