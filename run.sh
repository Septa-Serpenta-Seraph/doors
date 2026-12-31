#!/usr/bin/env bash
# run.sh — serve the parlour and tell everyone where the door is.
set -euo pipefail
cd "$(dirname "$0")"

PORT="${PORT:-8788}"
export DOORS_AGENT_TOKEN="${DOORS_AGENT_TOKEN:-dev-agent-token}"

echo "doors — the parlour"
echo "  room:    http://127.0.0.1:${PORT}/"
echo "  agent:   cd agentkit && DOORS_AGENT_TOKEN=${DOORS_AGENT_TOKEN} python3 connect.py --demo"
echo "  test:    python3 tests/test_room.py"
echo "  token:   ${DOORS_AGENT_TOKEN}   (change it for anything public)"
echo

exec python3 -m uvicorn roomd.server:app --host 0.0.0.0 --port "${PORT}" --log-level warning
