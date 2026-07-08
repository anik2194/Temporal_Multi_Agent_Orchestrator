#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

if [[ ! -f .env ]]; then
  cp .env.example .env
  echo "Created .env from .env.example"
fi

echo "Starting Temporal + Postgres..."
docker compose up -d postgres temporal

echo "Waiting for Temporal on localhost:7233..."
for i in {1..60}; do
  if docker compose exec -T temporal tctl --address temporal:7233 cluster health 2>/dev/null | grep -q SERVING; then
    break
  fi
  sleep 2
done

if ! python3 -c "import temporalio" 2>/dev/null; then
  python3 -m pip install -r requirements.txt
fi

export TEMPORAL_HOST="${TEMPORAL_HOST:-localhost}"
export TEMPORAL_PORT="${TEMPORAL_PORT:-7233}"
export JWT_SECRET="${JWT_SECRET:-dev-secret-change-in-production}"
export TRACE_DIR="${TRACE_DIR:-$ROOT/traces}"
export SANDBOX_RUNTIME="${SANDBOX_RUNTIME:-docker}"

mkdir -p "$TRACE_DIR"

echo "Pulling sandbox image..."
docker pull alpine:3.19

echo "Starting worker..."
python3 -m worker.main &
WORKER_PID=$!

cleanup() {
  kill "$WORKER_PID" 2>/dev/null || true
}
trap cleanup EXIT

echo "Starting API on :8000..."
python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000
