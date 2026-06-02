#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ENV_FILE="$ROOT/.env"
EXAMPLE="$ROOT/.env.example"

if [[ ! -f "$EXAMPLE" ]]; then
  echo "Missing .env.example" >&2
  exit 1
fi

if [[ -f "$ENV_FILE" ]]; then
  echo ".env already exists at $ENV_FILE"
else
  cp "$EXAMPLE" "$ENV_FILE"
  echo "Created .env from .env.example"
  echo "Edit $ENV_FILE for SMTP_* and OPENAI_API_KEY."
fi
