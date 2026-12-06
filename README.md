# Metrix

Track habits and personal data day by day, and see them as year heatmaps, streaks and monthly totals.

- **Vue 3 + Vuetify** frontend (`src/`)
- **FastAPI + SQLModel (SQLite)** backend (`server/`)
- **Strava sync**: activities are imported, and metrics like "days ran" or "km run per day" are derived from them.

## Concepts

| Thing | What it is |
|---|---|
| **Metric** | Anything tracked per day. Its type is `boolean` (habit done/not done), `count`, `number` or `duration`. It can have an optional unit and a **daily goal**. |
| **Entry** | One value for one metric on one day. |
| **Source** | `manual`: you log entries yourself. `activity`: entries are computed from synced activities through a filter (activity types plus an aggregation: count, distance, moving time or elevation). |
| **Done day** | `value >= goal`, or `value > 0` when there is no goal. Streaks and completion rates count done days. The current streak stays alive until today is over. |

## Setup

### Backend

```bash
cd server
python -m venv .venv          # or: uv venv
.venv/bin/pip install -r requirements-dev.txt
cp .env.example .env          # add your Strava keys (optional)
.venv/bin/uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/docs. Tests: `.venv/bin/python -m pytest`.

### Frontend

```bash
npm install
npm run dev
```

Open http://localhost:5173. Vite proxies `/api` to the backend on port 8000.

## Connect Strava

1. Create an app at https://www.strava.com/settings/api and set **Authorization Callback Domain** to `localhost`.
2. Put `STRAVA_CLIENT_ID` and `STRAVA_CLIENT_SECRET` in `server/.env`, then restart the server.
3. In the app, open **Integrations** and click **Connect**. The first connection imports your whole history.
4. Create a metric, choose **From activities**, then pick types (e.g. `Run`, `TrailRun`) and a daily value (e.g. *Did any activity* gives "days ran").

**Sync now** fetches new activities (plus the last 2 days, to catch edits). Activity metrics recompute after every sync.

## Garmin and other sources

Garmin has no open public API. Activities from any source can be pushed to the import endpoint, for example from a script using the unofficial [`garminconnect`](https://github.com/cyberjunky/python-garminconnect) library or from a FIT/CSV export:

```bash
curl -X POST localhost:8000/api/activities/import/garmin \
  -H 'Content-Type: application/json' \
  -d '[{"external_id":"123","day":"2026-12-01","type":"Run","distance_m":5000,"moving_time_s":1500}]'
```

To add a full OAuth provider, implement `ActivityProvider` (`server/app/providers/base.py`) and register it in `server/app/providers/__init__.py`.

## Project layout

```
server/app/
  models.py            tables: Metric, Entry, Activity, Integration
  stats.py             streak and summary calculations
  activity_metrics.py  derives entries from activities
  routers/             /api/metrics..., /api/integrations..., /api/activities...
  providers/strava.py  OAuth, token refresh, activity sync
src/
  api.ts               typed API client
  components/          YearHeatmap, MonthlyBars, MetricCard, MetricFormDialog, EntryDialog
  views/               Dashboard, Metric detail, Integrations
```

## Next ideas

- Auth and multiple users (everything is single-user right now)
- Scheduled background sync, or Strava webhooks
- Reminders, weekly or monthly goals, and metric correlations
