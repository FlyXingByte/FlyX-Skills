#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
HOST="${HOST:-127.0.0.1}"
PORT="${PORT:-8765}"
python3 "$SCRIPT_DIR/scripts/frontend_server.py" --host "$HOST" --port "$PORT" --open-browser
