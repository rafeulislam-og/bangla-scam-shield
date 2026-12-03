#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

echo "===================================================================="
echo "  BANGLA SCAM SHIELD - Local Dev Launcher"
echo "  SPOT THE TRAP. BEFORE YOU TAP. | Developed by RAFEUL"
echo "===================================================================="

if [ ! -d ".venv" ]; then
  echo "[1/4] Creating Python virtual environment..."
  python3 -m venv .venv
  .venv/bin/pip install -r requirements.txt
fi

if [ ! -d "frontend/node_modules" ]; then
  echo "[2/4] Installing frontend dependencies..."
  (cd frontend && npm install)
fi

if [ ! -f "models/scam_shield_model.joblib" ]; then
  echo "[3/4] Downloading datasets and training local ML model..."
  .venv/bin/python -m backend.ml.datasets --download --prepare
  .venv/bin/python -m backend.ml.train
fi

echo "[4/4] Starting local FastAPI backend (8000) & Vite frontend (5173)..."
.venv/bin/uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!
trap 'kill $BACKEND_PID 2>/dev/null || true' EXIT

sleep 2
echo "Open http://127.0.0.1:5173 in your browser."
(cd frontend && npm run dev)
