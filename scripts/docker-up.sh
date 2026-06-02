#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "Step 1/3: Ensure .env exists"
bash "$(dirname "$0")/setup-env.sh"

echo "Step 2/3: Build images"
docker compose build

echo "Step 3/3: Start stack (http://localhost:8080)"
docker compose up
