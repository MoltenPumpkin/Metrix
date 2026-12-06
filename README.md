# Metrix

A small app for tracking habits and other personal data day by day, and seeing them as a year heatmap with streaks and totals.

It is a learning project, so it is kept deliberately small: one Python server, one SQLite file, and a Vue frontend with two pages.

**New to Vue or FastAPI?** [`learning/`](learning/) is a course of 14 small, self-checking assignments that rebuild this app step by step.

## Features

- Create **metrics** of two kinds:
  - **Yes/no habits**, such as "Meditate" or "No sugar".
  - **Numbers** with an optional unit and daily goal, such as "Water: 8 glasses" or "Run: 5 km".
- Log a value for any day, with an optional note.
- See a GitHub-style heatmap of the past year, your current and longest streak, completion rate, and totals.

## Architecture overview

```mermaid
flowchart LR
    subgraph Browser
        UI["Vue 3 + Vuetify<br/>views/ and components/"]
        Client["src/api.ts<br/>typed fetch client"]
        UI --> Client
    end

    subgraph "Python server (server/app)"
        Routes["routes.py<br/>FastAPI endpoints"]
        Stats["stats.py<br/>streaks & totals<br/>(pure functions)"]
        Models["models.py / schemas.py<br/>SQLModel tables & bodies"]
        DB["db.py<br/>engine & sessions"]
        Routes --> Stats
        Routes --> Models
        Routes --> DB
    end

    SQLite[("metrix.db<br/>SQLite file")]

    Client -- "JSON over HTTP /api/..." --> Routes
    DB --> SQLite
```

### How a request flows

Here is what happens when you tick "done" for today on a habit:

1. `MetricCard.vue` calls `api.setEntry(metricId, '2026-12-06', 1)` in `src/api.ts`.
2. `api.ts` sends `PUT /api/metrics/1/entries/2026-12-06` with the body `{"value": 1, "note": ""}`. In development, Vite forwards `/api/*` to the Python server on port 8000.
3. FastAPI matches the URL to `put_entry` in `server/app/routes.py`. It validates the body against the `EntryWrite` schema and gives the function a database session from `db.get_session`.
4. `put_entry` creates or updates the `Entry` row and returns it as JSON.
5. The card then reloads its entries and stats. `GET /stats` loads the metric's values and passes them to `stats.compute_stats`, which works out the streaks.

### Data model

There are only two tables:

| Table | Columns | Notes |
|---|---|---|
| `metric` | `id`, `name`, `description`, `kind` (`boolean` or `number`), `unit`, `goal`, `color`, `icon`, `created_at` | Something you track. |
| `entry` | `id`, `metric_id`, `day`, `value`, `note` | One value per metric per day (unique on `metric_id` + `day`). Yes/no habits store `1` for done. |

**When does a day count as "done"?** When its value is at least the goal, or above zero if the metric has no goal. This rule lives in `is_done` in `server/app/stats.py`, with a copy in `src/api.ts` for the heatmap colours. The **current streak** counts back from today. If today isn't logged yet the streak isn't broken, because the day isn't over.

### Design choices

- **Stats are calculated on request**, not stored. It's simpler, and fast enough for a few years of daily data.
- **Calculations are pure functions** (`stats.py`) with no database access, so they're easy to test.
- **Days are `YYYY-MM-DD` strings in local time** everywhere. Going through UTC timestamps can shift an entry to the wrong day near midnight.
- **No login.** The app assumes one user.
- **Tables are created on startup** (`db.init_db`). If you change a model, delete `server/metrix.db`. A migration tool such as Alembic would be the next step.

### Project layout

```
server/                 Python API
  app/
    main.py             creates the FastAPI app, mounts routes under /api
    routes.py           all HTTP endpoints
    models.py           database tables: Metric, Entry
    schemas.py          request/response bodies: MetricUpdate, EntryWrite, MetricStats…
    stats.py            streak and total calculations
    db.py               database engine and per-request sessions
  tests/                pytest: test_stats.py (pure functions), test_api.py (HTTP)
  pyproject.toml        ruff, mypy and pytest settings
  requirements*.txt     dependencies

learning/               step-by-step assignments that rebuild this app (see learning/README.md)

src/                    Vue frontend
  main.ts               creates the Vue app
  api.ts                typed API client and shared helpers (isDone, formatValue)
  router/index.ts       routes: / and /metrics/:id
  views/
    DashboardView.vue   all metrics as cards
    MetricView.vue      one metric: stats, heatmap, entries table
  components/
    MetricCard.vue      dashboard card
    YearHeatmap.vue     the calendar heatmap (plain SVG)
    MetricFormDialog.vue  create/edit a metric
    EntryDialog.vue     log/edit one day
  utils/dates.ts        local-date helpers
```

## Getting started

You need **Python 3.12+** and **Node 22+**.

### 1. Start the server

```bash
cd server
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/uvicorn app.main:app --reload
```

The API runs at http://localhost:8000. Interactive docs, where you can try every endpoint, are at http://localhost:8000/docs.

On Windows, use `.venv\Scripts\` instead of `.venv/bin/`.

### 2. Start the frontend

In a second terminal, from the project root:

```bash
npm install
npm run dev
```

Open http://localhost:5173.

## Checks

The same checks run in CI (`.github/workflows/ci.yml`) on every pull request.

### Python (from `server/`)

| Command | What it does |
|---|---|
| `.venv/bin/ruff format .` | Formats the code. |
| `.venv/bin/ruff check .` | Lints the code, including docstrings (Google style). Add `--fix` to fix what it can. |
| `.venv/bin/mypy app tests` | Type-checks in strict mode. |
| `.venv/bin/pytest` | Runs the tests. |

### TypeScript (from the project root)

| Command | What it does |
|---|---|
| `npm run check` | Runs all of the checks below. |
| `npm run type-check` | Type-checks `.ts` and `.vue` files with `vue-tsc`. |
| `npm run lint` | Runs oxlint, then ESLint with type-aware strict rules. `npm run lint:fix` fixes what it can. |
| `npm run format` | Formats with Prettier. `npm run format:check` only reports. |

The recommended VS Code extensions (`.vscode/extensions.json`) run these as you type.

## Ideas for later

- Import runs from Strava or Garmin, and add metrics computed from them.
- Weekly or monthly goals.
- Reminders.
- Logins, for more than one user.
