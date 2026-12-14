import asyncio
import json
from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.security import require_api_key
from app.services.analytics import analytics_service

router = APIRouter(dependencies=[Depends(require_api_key)])


async def event_generator(db: AsyncSession):
    """Generate SSE events with live analytics updates every 3 seconds."""
    while True:
        try:
            overview = await analytics_service.get_overview(db)
            series = await analytics_service.get_time_series(db, hours=1)
            sources = await analytics_service.get_source_breakdown(db)

            payload = {
                "type": "analytics_update",
                "timestamp": datetime.now(UTC).replace(tzinfo=None).isoformat(),
                "overview": overview,
                "recent_timeseries": series[-5:] if series else [],
                "sources": sources,
            }
            yield f"data: {json.dumps(payload)}\n\n"
        except Exception as e:
            error_payload = {"type": "error", "message": str(e)}
            yield f"data: {json.dumps(error_payload)}\n\n"

        await asyncio.sleep(3)


@router.get("/live")
async def live_stream(db: AsyncSession = Depends(get_db)):
    """SSE endpoint streaming real-time analytics updates."""
    return StreamingResponse(
        event_generator(db),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
