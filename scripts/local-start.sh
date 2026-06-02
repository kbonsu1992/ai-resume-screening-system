#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

if [[ ! -d "$BACKEND/.venv" ]]; then
  echo "Running first-time setup..."
  bash "$SCRIPT_DIR/local-setup.sh"
fi

bash "$SCRIPT_DIR/setup-env.sh"

echo "Starting backend (http://localhost:8000) and frontend (http://localhost:5173)"
echo "Press Ctrl+C to stop both."

# shellcheck disable=SC1091
source "$BACKEND/.venv/bin/activate"
trap 'kill 0' EXIT
(cd "$BACKEND" && uvicorn app.main:app --reload --host 127.0.0.1 --port 8000) &
(cd "$FRONTEND" && npm run dev) &
wait
