# 05 · FastAPI with a database

| | |
|---|---|
| **Track** | Python |
| **You'll build** | The metric endpoints from `server/app/routes.py`, now saving to SQLite |
| **Time** | 1–1.5 hours |
| **Prerequisites** | [03 · Database models](../03-database-models/) and [04 · FastAPI basics](../04-fastapi-basics/) |

## What you'll learn

- **Dependency injection** with `Depends`: how each request gets its own database session
- `Annotated` type aliases that keep endpoint signatures short
- The full set of **CRUD** operations: Create, Read, Update, Delete
- **Partial updates** with `PATCH` and `model_dump(exclude_unset=True)`
- Separate models for input (`MetricCreate`, `MetricUpdate`) and storage (`Metric`)
- Running setup code when the server starts, with a **lifespan** function
- Swapping the real database for a test one with `app.dependency_overrides`

## Background

### Dependencies

An endpoint can ask FastAPI for a value by declaring a parameter with `Depends(some_function)`. FastAPI calls the function for every request and passes in the result. If the function **yields**, the code after `yield` runs once the response has been sent, which is ideal for closing a session:

```python
def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session            # the endpoint runs here
                                 # the session closes when the with-block ends

SessionDep = Annotated[Session, Depends(get_session)]

@app.get("/things")
def list_things(session: SessionDep) -> list[Thing]:
    return list(session.exec(select(Thing)))
```

Because the session comes from a dependency, tests can replace it:

```python
app.dependency_overrides[get_session] = get_test_session
```

### Input models vs. table models

Clients shouldn't be able to choose an `id`, and for `PATCH` every field must be optional. So Metrix has three related models (in `models.py`, provided):

| Model | Used for | Fields |
|---|---|---|
| `MetricBase` | shared definitions | `name`, `description`, `kind`, `unit`, `goal` |
| `Metric(MetricBase, table=True)` | the database table, and responses | `id` + `MetricBase` |
| `MetricCreate(MetricBase)` | `POST` body | `MetricBase` |
| `MetricUpdate` | `PATCH` body | every field optional |

### Partial updates

For `PATCH {"name": "Water"}`, only `name` should change. `body.model_dump(exclude_unset=True)` returns only the fields the client actually sent, and `metric.sqlmodel_update(that_dict)` copies them onto the row.

## Your task

`exercise/models.py` is complete. Fill in the TODOs in:

### 1. `exercise/db.py`

- **`get_session()`**: yield a `Session` on `engine`, closing it afterwards.

### 2. `exercise/main.py`

- **`get_metric_or_404(session, metric_id)`**: return the metric, or raise a 404 with detail `"Metric not found"`. Use `session.get(Metric, metric_id)`.
- The endpoints:

| Endpoint | Behaviour |
|---|---|
| `GET /api/metrics` | All metrics, ordered by id. |
| `POST /api/metrics` | Create from `MetricCreate`; return it with status **201**. Use `Metric.model_validate(body)` to turn the body into a table row. |
| `GET /api/metrics/{metric_id}` | One metric, or 404. |
| `PATCH /api/metrics/{metric_id}` | Change only the fields sent; return the updated metric. 404 if missing. |
| `DELETE /api/metrics/{metric_id}` | Delete it and return **204** with no body. 404 if missing. |

The tests use an in-memory database through `dependency_overrides`, so they never touch `metrix.db`.

## Check your work

```bash
learning/check.sh 05
```

To try it by hand, run the server from this folder and open http://localhost:8000/docs:

```bash
../../../server/.venv/bin/uvicorn main:app --reload --app-dir exercise
```

## Hints

<details>
<summary>Hint 1: ordering</summary>

`select(Metric).order_by(Metric.id)` works at runtime. mypy (assignment 07) prefers `order_by(col(Metric.id))`, where `col` comes from `sqlmodel`.
</details>

<details>
<summary>Hint 2: a 204 response</summary>

Use `@app.delete(..., status_code=204)` and return `Response(status_code=204)` (from `fastapi`), so no JSON body is sent.
</details>

## Stretch goals

- Validate that `name` isn't empty: in `MetricBase`, use `name: str = Field(min_length=1)`. What status does an empty name get now?
- Stop the server, start it again, and check your metrics are still there. Where are they stored?

## How this maps to Metrix

This is nearly all of the metrics half of `server/app/routes.py`. `server/app/db.py` has the same `get_session`, and `server/tests/conftest.py` uses the same override trick.
