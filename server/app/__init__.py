"""Metrix API server.

A small FastAPI application that stores daily metrics (habits, measurements)
in SQLite and computes streaks and summary statistics for them.

Modules:
    main: Creates the FastAPI app and wires everything together.
    routes: HTTP endpoints under ``/api``.
    models: Database tables (SQLModel).
    schemas: Request/response bodies that are not tables.
    stats: Pure functions that calculate streaks and totals.
    db: Database engine and per-request sessions.
"""
