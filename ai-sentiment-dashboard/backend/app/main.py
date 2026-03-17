from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.api.routes import sentiment, analytics, stream, trends
from app.core.config import settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="AI Sentiment Dashboard API",
    description="Real-time sentiment analysis and trend detection from social media comments",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sentiment.router, prefix="/api/sentiment", tags=["Sentiment"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(stream.router, prefix="/api/stream", tags=["Stream"])
app.include_router(trends.router, prefix="/api/trends", tags=["Trends"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}
