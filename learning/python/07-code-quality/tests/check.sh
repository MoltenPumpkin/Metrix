#!/usr/bin/env bash
# Checks for assignment 07: formatting, linting, type checking, then behaviour.
# Called by learning/check.sh with the Python interpreter and the folder to check.
set -uo pipefail
PYTHON="$1"
CODE="$2"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CONFIG="$HERE/pyproject.toml"
failed=0

step() {
  echo "--- $1"
  shift
  "$@" || failed=1
}

step "ruff format --check" "$PYTHON" -m ruff format --check --config "$CONFIG" "$CODE"
step "ruff check" "$PYTHON" -m ruff check --config "$CONFIG" "$CODE"
step "mypy" "$PYTHON" -m mypy --config-file "$CONFIG" "$CODE"
step "pytest" env PYTHONPATH="$CODE" "$PYTHON" -m pytest -q "$HERE"

if [[ $failed -eq 0 ]]; then echo "All checks passed."; else echo "Some checks failed."; fi
exit $failed
