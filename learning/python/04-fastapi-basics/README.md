# 04 · FastAPI basics

| | |
|---|---|
| **Track** | Python |
| **You'll build** | A first version of the Metrix API, storing metrics in a Python dict |
| **Time** | 1 hour |
| **Prerequisites** | [02 · Stats summary](../02-stats-summary/) (Pydantic models) |

## What you'll learn

- What an HTTP API is: methods, paths, status codes and JSON
- Creating a **FastAPI** app and declaring endpoints with decorators
- **Path parameters** (`/metrics/{metric_id}`) and **query parameters** (`?kind=number`)
- Request bodies validated by Pydantic
- Returning errors with `HTTPException`
- Testing an API with `TestClient`, and exploring it at `/docs`

## Background

### HTTP in one minute

The frontend and the server talk over HTTP. Each request has a **method** and a **path**, and each response has a **status code** and usually a JSON body:

| Request | Meaning | Typical status |
|---|---|---|
| `GET /api/metrics` | List metrics | `200 OK` |
| `POST /api/metrics` with a JSON body | Create a metric | `201 Created` |
| `GET /api/metrics/7` | Get metric 7 | `200 OK`, or `404 Not Found` |

If the body is invalid, FastAPI answers `422 Unprocessable Entity` for you.

### FastAPI

```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class Greeting(BaseModel):
    text: str

@app.get("/hello/{name}")                      # path parameter
def hello(name: str, shout: bool = False) -> Greeting:   # shout is a query parameter: ?shout=true
    text = f"Hello {name}"
    return Greeting(text=text.upper() if shout else text)

@app.post("/echo", status_code=201)
def echo(body: Greeting) -> Greeting:          # a Pydantic parameter is read from the JSON body
    return body
```

FastAPI reads the type hints to decide where each parameter comes from, validates it, and converts the return value to JSON. Raise `HTTPException(status_code=404, detail="Not found")` to answer with an error.

### Trying it out

From this assignment's folder, run the server:

```bash
../../../server/.venv/bin/uvicorn main:app --reload --app-dir exercise
```

Then open http://localhost:8000/docs. FastAPI builds this page from your code, and you can send requests from it.

## Your task

Work in `exercise/main.py`. Metrics live in the `METRICS` dict, keyed by id, and the next id comes from `next_id()`. There's no database yet; that arrives in assignment 05.

Two models are provided: `MetricCreate` (what the client sends) and `Metric` (what the server returns, adding `id`).

Implement these endpoints:

| Endpoint | Behaviour |
|---|---|
| `GET /api/health` | Return `{"ok": true}`. |
| `POST /api/metrics` | Create a metric from a `MetricCreate` body, give it the next id, store it, and return it with status **201**. |
| `GET /api/metrics` | Return all metrics as a list, oldest first. With `?kind=boolean` or `?kind=number`, return only metrics of that kind. |
| `GET /api/metrics/{metric_id}` | Return one metric, or **404** with `detail` `"Metric not found"`. |

## Check your work

```bash
learning/check.sh 04
```

## Hints

<details>
<summary>Hint 1: a 201 status</summary>

Pass `status_code=201` to the decorator: `@app.post("/api/metrics", status_code=201)`.
</details>

<details>
<summary>Hint 2: an optional query parameter</summary>

`kind: MetricKind | None = None`. FastAPI treats any simple parameter that isn't in the path as a query parameter, and the `None` default makes it optional.
</details>

<details>
<summary>Hint 3: building a Metric from a MetricCreate</summary>

`Metric(id=new_id, **body.model_dump())` copies every field from the body.
</details>

## Stretch goals

- Add `DELETE /api/metrics/{metric_id}` returning **204**.
- Reject duplicate names with **409 Conflict**.

## How this maps to Metrix

`server/app/main.py` creates the app, and the metric endpoints are in `server/app/routes.py`. The real app keeps metrics in a database instead of a dict; you'll make that switch next.
