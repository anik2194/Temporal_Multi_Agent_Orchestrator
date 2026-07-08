#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

TOKEN=$(JWT_SECRET="${JWT_SECRET:-dev-secret-change-in-production}" python3 - <<'PY'
import os, jwt
print(jwt.encode({"sub": "test"}, os.environ["JWT_SECRET"], algorithm="HS256"))
PY
)

echo "Creating run..."
RUN_ID=$(curl -s -X POST http://localhost:8000/runs \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"task":"Summarize documents"}' | python3 -c "import sys,json; print(json.load(sys.stdin)['run_id'])")

echo "Run ID: $RUN_ID"
echo "Streaming events..."
curl -sN -H "Authorization: Bearer $TOKEN" "http://localhost:8000/runs/$RUN_ID/stream" | head -n 20

echo ""
echo "Final status:"
curl -s -H "Authorization: Bearer $TOKEN" "http://localhost:8000/runs/$RUN_ID"
echo ""
