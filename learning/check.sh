#!/usr/bin/env bash
# Run the tests of one assignment, like submitting on a coding site.
#
# Usage (from anywhere in the repo):
#   learning/check.sh 01              test your code in 01-*/exercise
#   learning/check.sh 01 --solution   test the reference solution instead
#   learning/check.sh 01 -k streak    pass extra options on to pytest (or vitest, e.g. -t name)
#   learning/check.sh --all           test every reference solution (used by CI)
set -euo pipefail

LEARNING="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(dirname "$LEARNING")"

# Prefer the server's virtualenv, which has every Python package the assignments need.
if [[ -x "$ROOT/server/.venv/bin/python" ]]; then
  PYTHON="$ROOT/server/.venv/bin/python"
elif [[ -x "$ROOT/server/.venv/Scripts/python.exe" ]]; then
  PYTHON="$ROOT/server/.venv/Scripts/python.exe"
else
  PYTHON="python3"
fi

# run_one <assignment dir>: run that assignment's checks with pytest or vitest.
run_one() {
  local dir="$1"
  local folder
  folder="$([[ -n "${SOLUTION:-}" ]] && echo solution || echo exercise)"
  echo "==> $(basename "$dir") ($folder)"
  if [[ -x "$dir/tests/check.sh" ]]; then
    "$dir/tests/check.sh" "$PYTHON" "$dir/$folder"
  elif compgen -G "$dir/tests/*.py" > /dev/null; then
    # Tests do plain imports (`from streaks import is_done`); PYTHONPATH decides
    # whether those find your code or the reference solution.
    PYTHONPATH="$dir/$folder" "$PYTHON" -m pytest -q "$dir" "${EXTRA[@]}"
  elif compgen -G "$dir/tests/*.test.ts" > /dev/null; then
    (cd "$ROOT" && npx vitest run --config learning/vitest.config.ts "$dir" "${EXTRA[@]}")
  else
    echo "    No automated tests: follow the checklist in $(basename "$dir")/README.md"
  fi
}

EXTRA=()

if [[ "${1:-}" == "--all" ]]; then
  export SOLUTION=1
  # Assignments live in track folders (python/, frontend/…); run them by number.
  while IFS= read -r dir; do
    run_one "$dir"
  done < <(for d in "$LEARNING"/*/[0-9][0-9]-*/; do echo "$(basename "$d") ${d%/}"; done | sort | cut -d' ' -f2-)
  exit 0
fi

if [[ -z "${1:-}" ]]; then
  sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
fi

number="$(printf '%02d' "$((10#$1))")"
matches=("$LEARNING"/*/"$number"-*/)
if [[ ! -d "${matches[0]}" ]]; then
  echo "No assignment numbered $number" >&2
  exit 1
fi
shift
for arg in "$@"; do
  if [[ "$arg" == "--solution" ]]; then export SOLUTION=1; else EXTRA+=("$arg"); fi
done
run_one "${matches[0]%/}"
