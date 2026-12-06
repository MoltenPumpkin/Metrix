"""Database engine and session handling.

The database location comes from the ``DATABASE_URL`` environment variable and
defaults to a SQLite file, ``metrix.db``, in the current working directory.
"""

import os
from collections.abc import Iterator

from sqlmodel import Session, SQLModel, create_engine

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./metrix.db")

# SQLite only allows a connection to be used by the thread that created it.
# FastAPI may run a request on a different thread, so that check is disabled.
_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args)


def init_db() -> None:
    """Create any tables that don't exist yet.

    Importing :mod:`app.models` registers the tables on ``SQLModel.metadata``.
    This does not alter existing tables; delete ``metrix.db`` after changing a
    model (or adopt a migration tool such as Alembic later).
    """
    from . import models  # noqa: F401

    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    """Yield a database session for one request.

    Used as a FastAPI dependency (``Depends(get_session)``); the session is
    closed automatically when the request finishes.

    Yields:
        An open SQLModel session.
    """
    with Session(engine) as session:
        yield session
