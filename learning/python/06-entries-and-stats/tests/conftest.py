"""Shared fixtures for assignment 06."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

import models  # noqa: F401  (registers the tables)
from db import get_session
from main import app


@pytest.fixture
def client() -> Iterator[TestClient]:
    """An API client backed by a fresh in-memory database.

    StaticPool makes every session share one connection, so the in-memory
    database survives from one request to the next.
    """
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    SQLModel.metadata.create_all(engine)

    def test_session() -> Iterator[Session]:
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = test_session
    yield TestClient(app)
    app.dependency_overrides.clear()
