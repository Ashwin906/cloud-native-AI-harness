import redis.asyncio as redis
from harness.config import settings

redis_client = redis.from_url(
    settings.redis_url,
    decode_responses=True,
    socket_timeout=None,
    socket_connect_timeout=5,
)

