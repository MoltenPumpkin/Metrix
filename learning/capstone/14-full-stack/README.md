# 14 · Capstone: the full app

| | |
|---|---|
| **Track** | Full stack |
| **You'll build** | Metrix itself: your server from assignment 06 and your pages from 08–13, joined up and styled with Vuetify |
| **Time** | 3–6 hours, over a few sessions |
| **Prerequisites** | All of assignments 01–13 |

## What you'll learn

- Running a frontend and a backend together in development, with Vite's **proxy**
- Using a **component library** (Vuetify) instead of hand-written HTML and CSS
- **Dialogs** and passing state between a page and the dialogs it opens
- Organising a real project: folders, modules, and the tooling from assignment 07 on everything
- Comparing your work with a reference and deciding what to change

## How this one works

There's no `exercise/` folder and no automated tests. You build in a **new, empty folder** of your own, following the steps below, and check each step against the checklist. The reference solution is this repository's app: `server/` and `src/`. Look at it whenever you're stuck, but try each step first.

Start a scratch project outside this repository:

```bash
npm create vue@latest my-metrix     # choose TypeScript, Router, ESLint and Prettier
cd my-metrix
npm install vuetify vite-plugin-vuetify @mdi/font
mkdir server
```

## Steps

### 1. The server

Copy your solution to assignment 06 into `my-metrix/server/`. Then split `main.py` into a package, as `server/app/` does:

```
server/app/
  __init__.py   main.py   routes.py   models.py   schemas.py   stats.py   db.py
```

- `routes.py` uses an `APIRouter` with `prefix="/metrics"`; `main.py` includes it with `prefix="/api"`.
- Add `color: str` and `icon: str` to `MetricBase`, with the defaults from `server/app/models.py`.
- Add `Field(min_length=1, max_length=100)` to `name`.

- [ ] `uvicorn app.main:app --reload` starts, and http://localhost:8000/docs lists every endpoint.
- [ ] Copy `server/tests/` from this repository into yours: `pytest` passes.
- [ ] `ruff check .`, `ruff format --check .` and `mypy app tests` pass (copy `server/pyproject.toml`).

### 2. Connect the frontend to the server

In development, the page is served by Vite on port 5173 and the API by uvicorn on port 8000. A browser treats those as different sites, so add a **proxy**: Vite forwards `/api/...` requests to the server, and the browser only ever talks to Vite.

```ts
// vite.config.ts
server: {
  proxy: { '/api': 'http://localhost:8000' },
},
```

- [ ] With both servers running, `await fetch('/api/metrics').then((r) => r.json())` in the browser console returns your metrics.

### 3. Bring in your frontend code

Copy in your solutions: `api.ts` (09), the date helpers (08) into `src/utils/dates.ts`, `router.ts` (13, using `createWebHistory`), `App.vue`, `DashboardView.vue`, `MetricView.vue`, `YearHeatmap.vue` (12) and `MetricForm.vue` (11).

- [ ] `npm run dev` shows your dashboard with the metrics from your server.
- [ ] Clicking a metric opens its page; the browser's back button returns to the dashboard.

### 4. Vuetify

Set it up as `src/vuetify.ts` and `src/main.ts` do, with `vuetify({ autoImport: true })` in `vite.config.ts`. Then replace the plain HTML, one component at a time:

| Plain HTML | Vuetify |
|---|---|
| `<header>` | `<v-app-bar>` inside `<v-app>`, with `<v-main>` around the `<RouterView>` |
| `<input>`, `<select>` | `<v-text-field>`, `<v-select>` |
| `<button>` | `<v-btn>` |
| The dashboard `<ul>` | A `<v-row>` of `<v-col>`s, each with a `MetricCard` (`<v-card>`) |
| Stat tiles | `<v-card variant="tonal">` |

- [ ] Everything still works, and looks like an app.

### 5. Creating, logging and deleting

- Wrap `MetricForm` in a `<v-dialog>` (see `MetricFormDialog.vue`). On the dashboard, a **New metric** button opens it, and on save the new metric's card appears.
- Build `EntryDialog.vue`: a switch for yes/no metrics, or a number field, plus a note, with **Save**, **Clear** and **Cancel**. Open it when a heatmap day is clicked.
- On `MetricCard`, a yes/no habit gets a one-click button that toggles today (your `HabitToggle` from assignment 10).
- On the metric page, add **Edit** and **Delete** buttons; Delete asks for confirmation first.

- [ ] You can create a habit, tick today, and see the streak go up.
- [ ] You can log a number for a past day from the heatmap, change it, and clear it.
- [ ] Deleting a metric returns you to the dashboard, and it's gone.

### 6. Quality

- [ ] `npm run type-check`, `npm run lint` and `npm run format:check` pass. Copy the scripts, `eslint.config.ts` and `.oxlintrc.json` from this repository.
- [ ] Every function and component has a doc comment.
- [ ] Copy `.github/workflows/ci.yml` and push to GitHub: both jobs go green.

### 7. Compare

Read through `server/app/` and `src/` side by side with your version. For each difference, decide which you prefer and why. Write down three things you'd change in yours, and three you'd change in the reference.

## Going further

These are deliberately left out of the reference app. Each is a good project on top of your capstone:

- **Strava or Garmin import.** Add an `Activity` table and an import endpoint, then metrics whose values are computed from activities ("days I ran", "km per day"). Strava has an OAuth API; Garmin needs an export file or an unofficial library.
- **Weekly goals.** "Run 3 times a week": a goal period on `Metric`, and stats per week (assignment 07's `weekly_totals` is a start).
- **Logins.** A `User` table, password hashing, and a session or token, so several people can use one server.
- **Migrations.** Add Alembic, so changing a model doesn't mean deleting the database.
- **Reminders.** A daily notification for habits not yet done.
