from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from fastapi import FastAPI

from harness.state.db import init_db
from harness.api.routes_run import router as runs_router
from harness.api.routes_stream import router as stream_router


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    yield


app = FastAPI(title="Cloud-Native AI Harness", lifespan=lifespan)

app.include_router(runs_router)
app.include_router(stream_router)
