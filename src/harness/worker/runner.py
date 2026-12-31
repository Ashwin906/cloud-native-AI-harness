from time import time
from harness.state.check_pointer import get_run, update_status, get_steps, add_step
from harness.worker.llm_client import call_llm
from harness.queue.event_bus import publish_event
from harness.queue.work_queue import deque
from harness.registry.loader import load_blueprint

import asyncio

async def process_run(run_id: str) -> None:
    run = await get_run(run_id)
    bp = load_blueprint(run.blueprint_id)

    await update_status(run_id, "RUNNING")

    steps = await get_steps(run_id)
    messages: list[dict[str, str]] = [
        {"role": "system", "content": bp.system_prompt}
    ]

    for step in steps:
        if step.type == "USER_PROMPT":
            messages.append({"role": "user", "content": step.payload["prompt"]})
        elif step.type == "LLM_RESPONSE":
            messages.append({"role": "assistant", "content": step.payload["text"]})

    reply = await call_llm(bp.model, messages)
    await add_step(run_id, len(steps), "LLM_RESPONSE", {"text": reply})
    await publish_event(run_id, "step.created", {"text": reply})

    await update_status(run_id, "COMPLETED")
    await publish_event(run_id, "run.completed", {"status": "COMPLETED"})

async def start_worker() -> None:
    while True:
        run_id = await deque()
        if run_id is None:
            continue
        try:
            await process_run(run_id)
        except Exception as e:
            print(f"Error processing run {run_id}: {e}")
            await update_status(run_id, "FAILED")


if __name__ == "__main__":
    asyncio.run(start_worker())