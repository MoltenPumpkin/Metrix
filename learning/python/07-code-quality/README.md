# 07 · Code quality: linting, formatting, types and docstrings

| | |
|---|---|
| **Track** | Python |
| **You'll build** | A clean version of a messy module, held to the same standard as `server/` |
| **Time** | 45 minutes–1 hour |
| **Prerequisites** | [01 · Streaks](../01-streaks/) |

## What you'll learn

- What **formatters**, **linters** and **type checkers** do, and why projects run all three
- Using **ruff** to format and lint, and reading its error codes
- Using **mypy** in strict mode
- Writing **Google-style docstrings**
- A classic Python bug: **mutable default arguments**

## Background

| Tool | Answers | Example |
|---|---|---|
| Formatter (`ruff format`) | "Does the code *look* consistent?" | Spacing, quotes, line length. It rewrites the file for you. |
| Linter (`ruff check`) | "Does the code have likely bugs or bad habits?" | Unused imports, `== None`, missing docstrings. |
| Type checker (`mypy`) | "Do the types fit together?" | Passing a `str` where a `date` is expected. |
| Tests (`pytest`) | "Does it do the right thing?" | `weekly_totals(...) == {...}` |

None of them replaces the others. CI runs all four on every pull request (see `.github/workflows/ci.yml`).

### Reading ruff errors

```
summary.py:8:31: B006 Do not use mutable data structures for argument defaults
```

That's the file, line and column, then a **rule code** and a message. Look a code up with `ruff rule B006`, or at https://docs.astral.sh/ruff/rules/. The letter prefix says which rule set it's from; this project's choice is in `pyproject.toml`.

### Strict mypy

In strict mode, every function needs type hints for its parameters and return value. This catches mistakes early, and the hints double as documentation.

### Google-style docstrings

```python
def week_start(day: date) -> date:
    """Return the Monday of the week containing ``day``.

    Args:
        day: Any date.

    Returns:
        The Monday on or before ``day``.
    """
```

The first line is a one-sentence summary in the imperative ("Return…", not "Returns…"). Then come sections such as `Args:`, `Returns:` and `Raises:`. A module needs a docstring too, at the top of the file.

## Your task

`exercise/summary.py` works for simple cases, but it's messy and has a bug. Make **all four checks** pass without changing what the functions are for:

1. **Formatting**: run the formatter, then look at what changed.
   ```bash
   server/.venv/bin/ruff format --config learning/python/07-code-quality/pyproject.toml learning/python/07-code-quality/exercise
   ```
2. **Linting**: fix every problem `ruff check` reports. Some can be fixed automatically with `--fix`; do the rest by hand so you understand them. Expect to:
   - remove unused and `*` imports
   - rename `WeekStart` and `Day` to follow Python naming conventions (`week_start`, `day`)
   - replace `== None` with `is None`
   - fix the mutable default argument (`result = {}`)
   - add a module docstring and a docstring for each function
3. **Types**: add type hints until mypy is happy. Values are a mapping of `date` to `float`; `best_week` may return `None`.
4. **Behaviour**: the tests expose two problems:
   - calling `weekly_totals` twice gives wrong totals, because of the mutable default;
   - when two weeks have the same total, the **earliest** week should win.

Rename `WeekStart` to `week_start`; the tests only import `weekly_totals`, `best_week` and `format_week`.

## Check your work

```bash
learning/check.sh 07
```

This runs `ruff format --check`, `ruff check`, `mypy` and `pytest`, and prints each tool's result.

## Hints

<details>
<summary>Hint 1: why is <code>result = {}</code> a bug?</summary>

Default values are created **once**, when the function is defined, not on every call. So every call that doesn't pass `result` shares the same dict, and totals from earlier calls leak into later ones. Create a new dict inside the function instead. `collections.defaultdict(float)` also removes the need for the `if ... is None` check.
</details>

<details>
<summary>Hint 2: choosing the earliest of the best</summary>

`max()` returns the first maximum it meets. If it meets the weeks in date order (`sorted(totals)`), the earliest one wins ties: `max(sorted(totals), key=lambda monday: totals[monday])`.
</details>

<details>
<summary>Hint 3: modern string formatting</summary>

`f"{start:%b %d}"` formats a date inside an f-string, and `f"{total:g}"` prints `12` rather than `12.0`.
</details>

## Stretch goals

- Run the same checks on the real server: from `server/`, run `.venv/bin/ruff check .` and `.venv/bin/mypy app tests`.
- Install the recommended VS Code extensions (`.vscode/extensions.json`) so ruff and mypy report problems as you type.
- Go back over your solutions to assignments 01–06 and make them pass these checks.

## How this maps to Metrix

`server/pyproject.toml` has the same ruff and mypy settings, and CI runs them on every pull request. Every function in `server/app/` has a docstring in this style.
