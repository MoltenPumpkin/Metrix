"""Application entry point.

Run the development server from the ``server/`` folder with::

    uvicorn app.main:app --reload

Interactive API docs are then at http://localhost:8000/docs.
"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from . import routes
from .db import init_db


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Create the database tables when the server starts."""
    init_db()
    yield


app = FastAPI(title="Metrix API", lifespan=lifespan)
app.include_router(routes.router, prefix="/api")


@app.get("/api/health")
def health() -> dict[str, bool]:
    """Report that the server is running."""
    return {"ok": True}
