from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from app.core.database import Base


class Trend(Base):
    __tablename__ = "trends"

    id = Column(Integer, primary_key=True, index=True)
    topic = Column(String(200), nullable=False)
    summary = Column(Text, nullable=True)
    keywords = Column(Text, nullable=True)          # JSON string list
    sentiment_avg = Column(Float, nullable=True)
    positive_pct = Column(Float, nullable=True)
    negative_pct = Column(Float, nullable=True)
    neutral_pct = Column(Float, nullable=True)
    comment_count = Column(Integer, default=0)
    source = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
