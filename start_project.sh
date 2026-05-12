#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/backend"
FRONTEND_DIR="$ROOT_DIR/frontend"

BACKEND_PID_FILE="$ROOT_DIR/.backend.pid"
FRONTEND_PID_FILE="$ROOT_DIR/.frontend.pid"

BACKEND_LOG="$ROOT_DIR/backend.log"
FRONTEND_LOG="$ROOT_DIR/frontend.log"

is_running() {
  local pid_file="$1"
  if [[ -f "$pid_file" ]]; then
    local pid
    pid="$(cat "$pid_file")"
    if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
      return 0
    fi
  fi
  return 1
}

echo "[1/4] Preparing backend environment..."
cd "$BACKEND_DIR"

if [[ ! -d ".venv_local" ]]; then
  python3 -m venv .venv_local
fi

.venv_local/bin/pip install --upgrade pip >/dev/null
.venv_local/bin/pip install -r requirements.txt >/dev/null

if [[ ! -f "model/rf_model.pkl" || ! -f "model/gb_model.pkl" || ! -f "model/feature_names.pkl" ]]; then
  echo "[2/4] Training model artifacts (first run only)..."
  .venv_local/bin/python model/train_model.py
else
  echo "[2/4] Model artifacts already present."
fi

if is_running "$BACKEND_PID_FILE"; then
  echo "[3/4] Backend already running (PID $(cat "$BACKEND_PID_FILE"))."
else
  echo "[3/4] Starting backend on http://127.0.0.1:8000 ..."
  nohup .venv_local/bin/uvicorn main:app --host 127.0.0.1 --port 8000 >"$BACKEND_LOG" 2>&1 &
  echo $! >"$BACKEND_PID_FILE"
fi

cd "$FRONTEND_DIR"
if [[ ! -d "node_modules" ]]; then
  echo "Installing frontend dependencies..."
  npm install >/dev/null
fi

if is_running "$FRONTEND_PID_FILE"; then
  echo "[4/4] Frontend already running (PID $(cat "$FRONTEND_PID_FILE"))."
else
  echo "[4/4] Starting frontend on http://127.0.0.1:5173 ..."
  nohup npm run dev -- --host 127.0.0.1 --port 5173 >"$FRONTEND_LOG" 2>&1 &
  echo $! >"$FRONTEND_PID_FILE"
fi

echo
echo "Project started."
echo "Frontend: http://127.0.0.1:5173"
echo "Backend:  http://127.0.0.1:8000"
echo "Logs:"
echo "  - $BACKEND_LOG"
echo "  - $FRONTEND_LOG"
