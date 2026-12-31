import json
from harness.queue.redis_client import redis_client
from collections.abc import AsyncGenerator
from typing import Any

async def publish_event(run_id: str, event_type: str, data: dict[str, Any]) -> None:
    payload = json.dumps({"type": event_type, "data": data})
    await redis_client.publish(f"run:{run_id}:events", payload)

async def subscribe_events(run_id: str) -> AsyncGenerator[dict[str,Any], None]:
    channel = f"run:{run_id}:events"
    pubsub = redis_client.pubsub()
    await pubsub.subscribe(channel)

    try:
        async for message in pubsub.listen():
            if message["type"] == "message":
                yield json.loads(message["data"])
    finally:
        try:
            await pubsub.unsubscribe(channel)
        finally:
            await pubsub.aclose()
