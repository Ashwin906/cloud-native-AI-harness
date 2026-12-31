from typing import Any

from sqlalchemy import select

from harness.state.db import get_session 
from harness.state.model import Run, Step, generate_uuid


async def create_run(blueprint_id: str, prompt: str) -> str:
    run_id = generate_uuid()

    async with get_session() as session:
        run = Run(
            id=run_id,
            blueprint_id=blueprint_id,
        )
        step = Step(
            run_id=run_id,
            step_index=0,
            type="USER_PROMPT",
            payload={"prompt": prompt},
        )

        session.add(run)
        session.add(step)
        await session.commit()

    return run_id

async def get_run(run_id: str) -> Run:
    async with get_session() as session:
        run = await session.get(Run, run_id)
        if run is None:
            raise ValueError(f"Run not found: {run_id}")
        return run



async def add_step(
    run_id: str, step_index: int, step_type: str, payload: dict[str, Any]
) -> None:
    async with get_session() as session:
        step = Step(
            run_id=run_id,
            step_index=step_index,
            type=step_type,
            payload=payload,
        )
        session.add(step)
        await session.commit()


async def get_steps(run_id: str) -> list[Step]:
    async with get_session() as session:
        stmt = (
            select(Step)
            .where(Step.run_id == run_id)
            .order_by(Step.step_index)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())


async def update_status(run_id: str, new_status: str) -> None:
    async with get_session() as session:
        run = await session.get(Run, run_id)
        if run is None:
            raise ValueError(f"Run with id {run_id!r} not found")

        run.status = new_status
        await session.commit()
