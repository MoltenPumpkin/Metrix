# Learning Metrix

A course of small, self-checking assignments that rebuild this repository's app from nothing, one idea at a time. Each one teaches a topic, gives you starter code with `TODO`s, and comes with tests you run to check your answer, the way a coding-practice site does.

By the last assignment you'll have built every part of Metrix yourself: the Python API in `server/` and the Vue app in `src/`.

## The assignments

| # | Assignment | You'll learn | Builds towards |
|---|---|---|---|
| | **Python track** | | |
| 01 | [Streaks](python/01-streaks/) | `date`/`timedelta`, sets, sorting, type hints | `server/app/stats.py` |
| 02 | [Stats summary](python/02-stats-summary/) | Pydantic models, comprehensions, pure functions | `stats.py`, `schemas.py` |
| 03 | [Database models](python/03-database-models/) | SQLModel tables, keys, sessions, queries, upserts | `models.py`, `db.py` |
| 04 | [FastAPI basics](python/04-fastapi-basics/) | HTTP, endpoints, path/query parameters, status codes | `main.py`, `routes.py` |
| 05 | [FastAPI with a database](python/05-fastapi-database/) | Dependency injection, CRUD, partial updates, test overrides | `routes.py`, `db.py` |
| 06 | [Entries and stats](python/06-entries-and-stats/) | Nested resources, `PUT`, date ranges, reusing pure logic | the whole server |
| 07 | [Code quality](python/07-code-quality/) | ruff, mypy, docstrings, mutable default bug | `server/pyproject.toml`, CI |
| | **Frontend track** | | |
| 08 | [TypeScript basics](frontend/08-typescript-basics/) | Types, unions, `Date`, Vitest | `src/api.ts`, `src/utils/dates.ts` |
| 09 | [API client](frontend/09-api-client/) | `fetch`, `async`/`await`, generics, mocking | `src/api.ts` |
| 10 | [Vue components](frontend/10-vue-components/) | SFCs, props, emits, `v-for`, `v-if` | `MetricCard.vue` |
| 11 | [Reactivity and forms](frontend/11-reactivity-and-forms/) | `ref`, `computed`, `watch`, `v-model` | `MetricFormDialog.vue` |
| 12 | [Heatmap](frontend/12-heatmap/) | Pure layout logic, SVG, colour scales | `YearHeatmap.vue` |
| 13 | [Router and pages](frontend/13-router-and-pages/) | Vue Router, loading/error states, `vi.mock` | `src/router/`, `src/views/` |
| | **Capstone** | | |
| 14 | [The full app](capstone/14-full-stack/) | Proxy, Vuetify, dialogs, putting it together | everything |

Do them in order: each builds on the ones before, and later assignments include earlier answers as finished code. If you already know Python, you can start the frontend track at 08; it only needs the server's endpoints, which are described in 06.

## Setup

You need **Python 3.12+** and **Node 22+**. From the repository root:

```bash
cd server && python -m venv .venv && .venv/bin/pip install -r requirements-dev.txt && cd ..
```
```bash
npm install
```

The Python assignments use the server's virtualenv, so nothing else needs installing.

## How each assignment works

Every assignment folder looks like this:

```
NN-topic/
  README.md     what you'll learn, background, your task, hints, stretch goals
  exercise/     starter code with TODOs: this is where you work
  solution/     a reference answer: try not to peek until you've passed the tests!
  tests/        the tests that check your work
```

1. Read the `README.md`. The **Background** section teaches what you need.
2. Edit the files in `exercise/`.
3. Run the tests from the repository root:

   ```bash
   learning/check.sh 01
   ```

   At first everything fails (sometimes the tests can't even import your code yet). That's expected. Keep going until they all pass.
4. Compare with `solution/`, and with the matching file in the real app (each README says which, under **How this maps to Metrix**).
5. Try a **stretch goal** if you want more practice.

To see the reference solution pass the same tests:

```bash
learning/check.sh 01 --solution
```

Your work in `exercise/` is just files in this repository. Commit it to your own branch if you want to keep it.

## Tips

- **Read the tests.** They're the precise specification: the inputs they use and the results they expect.
- **Use the hints in order**, and only when you're stuck. Each one gives away a little more.
- **Run one test** while you work on it: extra options go to the test runner, so `learning/check.sh 01 -k current_streak` for pytest, or `learning/check.sh 08 -t isDone` for Vitest.
- **Explore in a REPL.** `server/.venv/bin/python` for Python; your browser's console for JavaScript.
- **Editor support.** For type errors and autocomplete in the frontend assignments, open the repository in VS Code with the recommended extensions. `npx vue-tsc --noEmit -p learning` type-checks them from the command line.

## How the checking works

- `learning/check.sh` finds the assignment folder by number. For Python, it runs `pytest` with `PYTHONPATH` set to `exercise/` (or `solution/`); for TypeScript and Vue, it runs Vitest with `learning/vitest.config.ts`, which rewrites the tests' `../exercise/` imports to `../solution/` when asked.
- Assignment 07 also runs ruff and mypy, through its own `tests/check.sh`.
- CI runs `learning/check.sh --all` on every pull request, which checks that every reference solution still passes its tests.
