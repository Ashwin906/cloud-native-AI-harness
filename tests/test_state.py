import uuid
from collections.abc import AsyncGenerator

import pytest
from sqlalchemy import inspect
from sqlalchemy.exc import IntegrityError

import harness.state.model  
from harness.state.check_pointer import add_step, create_run, get_steps, update_status
from harness.state.db import async_engine, get_session, init_db
from harness.state.model import Run


@pytest.fixture(autouse=True)
async def _setup_and_cleanup_db() -> AsyncGenerator[None, None]:
    """Initialize tables before each test and dispose pooled connections afterward."""
    await init_db()
    yield
    await async_engine.dispose()


async def test_init_db_creates_tables() -> None:
    async with async_engine.connect() as conn:
        table_names = await conn.run_sync(
            lambda sync_conn: inspect(sync_conn).get_table_names()
        )
    assert "runs" in table_names
    assert "steps" in table_names


async def test_create_run_persists_run_and_initial_step() -> None:
    run_id = await create_run(blueprint_id="bp-test", prompt="hello harness")
    uuid.UUID(run_id)  
    async with get_session() as session:
        run = await session.get(Run, run_id)

    assert run is not None
    assert run.blueprint_id == "bp-test"
    assert run.status == "PENDING"

    steps = await get_steps(run_id)
    assert len(steps) == 1
    assert steps[0].step_index == 0
    assert steps[0].type == "USER_PROMPT"
    assert steps[0].payload == {"prompt": "hello harness"}


async def test_add_step_and_get_steps_ordered() -> None:
    run_id = await create_run(blueprint_id="bp-order", prompt="start")

    await add_step(run_id, step_index=2, step_type="TOOL_RESULT", payload={"ok": True})
    await add_step(run_id, step_index=1, step_type="TOOL_CALL", payload={"tool": "echo"})

    steps = await get_steps(run_id)
    assert [s.step_index for s in steps] == [0, 1, 2]
    assert [s.type for s in steps] == ["USER_PROMPT", "TOOL_CALL", "TOOL_RESULT"]
    assert steps[1].payload == {"tool": "echo"}
    assert steps[2].payload == {"ok": True}


async def test_get_steps_unknown_run_returns_empty() -> None:
    steps = await get_steps(str(uuid.uuid4()))
    assert steps == []


async def test_add_step_duplicate_index_raises_integrity_error() -> None:
    run_id = await create_run(blueprint_id="bp-dup", prompt="start")
    await add_step(run_id, step_index=1, step_type="MODEL_OUTPUT", payload={"text": "hi"})

    with pytest.raises(IntegrityError):
        await add_step(run_id, step_index=1, step_type="MODEL_OUTPUT", payload={"text": "dup"})


async def test_update_status_updates_run_and_rejects_missing() -> None:
    run_id = await create_run(blueprint_id="bp-status", prompt="start")

    await update_status(run_id, "RUNNING")
    async with get_session() as session:
        run = await session.get(Run, run_id)
    assert run is not None
    assert run.status == "RUNNING"

    await update_status(run_id, "COMPLETED")
    async with get_session() as session:
        run = await session.get(Run, run_id)
    assert run is not None
    assert run.status == "COMPLETED"

    with pytest.raises(ValueError, match="not found"):
        await update_status(str(uuid.uuid4()), "FAILED")


async def test_get_session_rolls_back_on_exception() -> None:
    run_id = str(uuid.uuid4())

    with pytest.raises(RuntimeError, match="boom"):
        async with get_session() as session:
            session.add(Run(id=run_id, blueprint_id="bp-rollback"))
            await session.flush()
            raise RuntimeError("boom")

    async with get_session() as session:
        run = await session.get(Run, run_id)
    assert run is None
