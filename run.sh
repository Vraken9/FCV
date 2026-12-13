#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    RUN_PY=".venv/bin/python"
elif command -v python3 >/dev/null 2>&1 && python3 -c "import flask, ultralytics, cv2" >/dev/null 2>&1; then
    RUN_PY="python3"
else
    echo "[INFO] Environment belum siap. Menjalankan ./setup.sh terlebih dahulu..."
    bash ./setup.sh
    RUN_PY=".venv/bin/python"
fi

exec "$RUN_PY" app.py
