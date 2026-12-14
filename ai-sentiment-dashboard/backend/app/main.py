"""AI Sentiment Dashboard API."""

import logging
import re
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.api.routes import analytics, sentiment, stream, trends
from app.core.config import settings
from app.core.database import init_db
from app.security import RateLimitMiddleware, require_api_key
from app.services.openrouter import openrouter_service

logging.basicConfig(
    level=settings.LOG_LEVEL.upper(),
    format='{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","msg":"%(message)s"}',
)
logger = logging.getLogger("sentiment-api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if not settings.API_KEY:
        logger.warning("API_KEY unset: authentication DISABLED (dev mode only)")
    await init_db()
    yield


app = FastAPI(
    title="AI Sentiment Dashboard API",
    description="Real-time sentiment analysis and trend detection from social media comments",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
    redoc_url=None,
)

app.add_middleware(RateLimitMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins(),
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-API-Key"],
)

app.include_router(sentiment.router, prefix="/api/sentiment", tags=["Sentiment"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["Analytics"])
app.include_router(stream.router, prefix="/api/stream", tags=["Stream"])
app.include_router(trends.router, prefix="/api/trends", tags=["Trends"])


@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}


class ModelSwitch(BaseModel):
    model: str = Field(min_length=1, max_length=128)


@app.get("/api/config/llm", dependencies=[Depends(require_api_key)])
async def llm_config():
    return {
        "model": openrouter_service.model,
        "base_url": openrouter_service.base_url,
        "configured": bool(settings.OPENROUTER_API_KEY),
    }


@app.put("/api/config/llm/model", dependencies=[Depends(require_api_key)])
async def llm_set_model(payload: ModelSwitch):
    """Switch the OpenRouter model at runtime (any provider model id)."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._\-/:]*", payload.model):
        raise HTTPException(status_code=422, detail="Invalid model id")
    openrouter_service.set_model(payload.model)
    return {"model": openrouter_service.model}
