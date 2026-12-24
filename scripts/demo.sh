#!/usr/bin/env bash
# CanaryLoop end-to-end local demo (no cluster required).
# Runs: unit tests → start app → Selenium gate → break the canary → prove the gate trips.
set -euo pipefail

cd "$(dirname "$0")/.."
PORT="${PORT:-5000}"
export CANARYLOOP_BASE_URL="http://127.0.0.1:${PORT}"

echo "== 1. Unit tests (incl. canary error-rate gate) =="
python -m pytest tests/unit -q

echo "== 2. Start CanaryLoop (healthy) =="
PORT="$PORT" python run.py &
APP_PID=$!
trap 'kill $APP_PID 2>/dev/null || true' EXIT
sleep 3
curl -fs "http://127.0.0.1:${PORT}/healthz" && echo "  healthy ✓"

echo "== 3. Selenium gate against the healthy build =="
python -m pytest tests/selenium -q

echo "== 4. Simulate a broken canary (100% errors on /work) =="
kill $APP_PID 2>/dev/null || true
sleep 1
CANARYLOOP_SIMULATE_ERROR_RATE=1.0 PORT="$PORT" python run.py &
APP_PID=$!
sleep 3
if curl -fs "http://127.0.0.1:${PORT}/work" >/dev/null; then
  echo "  ERROR: /work unexpectedly succeeded" >&2; exit 1
fi
echo "  /work failing as expected — the Argo Rollouts analysis gate would abort this canary ✓"
python -m pytest tests/unit/test_canary_gate.py -q

echo "== Demo complete: healthy build passes, broken canary is caught =="
