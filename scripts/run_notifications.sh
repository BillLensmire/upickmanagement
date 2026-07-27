#!/usr/bin/env bash
# Simple helper to run the reminder notification processor in a loop.
# Usage: ./scripts/run_notifications.sh [interval_seconds]

set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON_BIN="${PROJECT_ROOT}/.venv/bin/python"
MANAGE_PY="${PROJECT_ROOT}/upick/manage.py"

# set variable for venv path
if [ -d "venv" ]; then
    VENV_PATH="venv"
elif [ -d ".venv" ]; then
    VENV_PATH=".venv"
elif [ -d "../venv" ]; then
    VENV_PATH="../venv"
elif [ -d "../.venv" ]; then
    VENV_PATH="../.venv"
else
    VENV_PATH="venv"
fi

source $VENV_PATH/bin/activate

# Allow overriding the loop interval (defaults to 60 seconds)
INTERVAL="${1:-60}"

# Allow overriding DJANGO_SETTINGS_MODULE from the environment (default to dev settings)
SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-upick.settings_production}"

if [[ ! -x "${PYTHON_BIN}" ]]; then
    echo "Python interpreter not found at ${PYTHON_BIN}. Did you create/activate the venv?" >&2
    exit 1
fi

if [[ ! -f "${MANAGE_PY}" ]]; then
    echo "manage.py not found at ${MANAGE_PY}." >&2
    exit 1
fi

trap 'echo; echo "Stopping process_notifications loop."; exit 0' SIGINT SIGTERM

echo "Running process_notifications every ${INTERVAL}s (settings: ${SETTINGS_MODULE})"
echo "Press Ctrl+C to stop."

while true; do
    echo "[$(date)] Executing process_notifications..."
    "${PYTHON_BIN}" "${MANAGE_PY}" process_notifications --settings="${SETTINGS_MODULE}" || \
        echo "process_notifications exited with code $?"
    sleep "${INTERVAL}"
done
