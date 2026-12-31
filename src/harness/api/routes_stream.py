import json
from collections.abc import AsyncGenerator
from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from harness.queue.event_bus import subscribe_events

router = APIRouter(prefix="/runs", tags=["stream"])


@router.get("/{run_id}/stream")
async def stream_run(run_id: str) -> StreamingResponse:
    async def event_generator() -> AsyncGenerator[str, None]:
        async for event in subscribe_events(run_id):
            yield f"data: {json.dumps(event)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )
