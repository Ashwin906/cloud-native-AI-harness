from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Any

from harness.registry.loader import load_blueprint
from harness.state.check_pointer import create_run, get_steps
from harness.queue.work_queue import enque

router = APIRouter(prefix="/runs", tags=["runs"])


class CreateRunRequest(BaseModel):
    blueprint_id: str
    prompt: str


@router.post("")
async def start_run(req: CreateRunRequest) -> dict[str, Any]:
    try:
        load_blueprint(req.blueprint_id)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="Blueprint not found")

    run_id = await create_run(req.blueprint_id, req.prompt)
    await enque(run_id)

    return {"run_id": run_id, "status": "PENDING"}


@router.get("/{run_id}")
async def get_run(run_id: str) -> dict[str, Any]:
    steps = await get_steps(run_id)
    if not steps:
        raise HTTPException(status_code=404, detail="Run not found")

    return {
        "run_id": run_id,
        "steps": [
            {
                "step_index": s.step_index,
                "type": s.type,
                "payload": s.payload,
            }
            for s in steps
        ],
    }
