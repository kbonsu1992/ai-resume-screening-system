#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BACKEND="$ROOT/backend"
FRONTEND="$ROOT/frontend"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

cd "$ROOT"

echo "Step 1/4: Ensure .env exists"
bash "$SCRIPT_DIR/setup-env.sh"

echo "Step 2/4: Python virtualenv + backend packages"
cd "$BACKEND"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
python -c "from app.main import app; print('Backend OK')"

echo "Step 3/4: Frontend packages"
cd "$FRONTEND"
npm install

echo ""
echo "Setup complete. Start with: ./scripts/local-start.sh"
