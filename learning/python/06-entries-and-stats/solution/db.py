"""Database engine and per-request sessions."""

from collections.abc import Iterator

from sqlmodel import Session, SQLModel, create_engine

# check_same_thread=False: FastAPI may use a session on a different thread
# from the one that created the connection, which SQLite forbids by default.
engine = create_engine("sqlite:///./metrix.db", connect_args={"check_same_thread": False})


def create_tables() -> None:
    """Create any tables that don't exist yet."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    """Yield a database session for one request, then close it."""
    with Session(engine) as session:
        yield session
