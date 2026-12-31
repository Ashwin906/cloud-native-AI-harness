from harness.queue.redis_client import redis_client

QUEUE_NAME = "harness:runs"

async def enque(run_id: str) -> None:
    await redis_client.rpush(QUEUE_NAME, run_id)

async def deque(timeout: int = 0) -> str:
    result = await redis_client.blpop([QUEUE_NAME], timeout=timeout)
    if result is None:
        raise ValueError("run_id is invalid")
    _, run_id = result
    return str(run_id)