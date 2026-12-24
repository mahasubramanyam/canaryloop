#!/usr/bin/env bash
# Append one immutable JSONL record per release event (blueprint step 6).
# Usage: scripts/release-ledger.sh <event> <image-ref> [commit]
#   event ∈ promoted | rolled-back | failed | canary-passed | canary-failed
set -euo pipefail

EVENT="${1:?event required}"
IMAGE="${2:?image-ref required}"
COMMIT="${3:-${GIT_COMMIT:-unknown}}"
LEDGER="${RELEASE_LEDGER:-release-ledger.jsonl}"
TS="$(date -u +%Y-%m-%dT%H:%M:%SZ)"

printf '{"ts":"%s","event":"%s","image":"%s","commit":"%s","env":"%s"}\n' \
  "$TS" "$EVENT" "$IMAGE" "$COMMIT" "${CANARYLOOP_ENV:-local}" >> "$LEDGER"
echo "ledger: $EVENT $IMAGE ($COMMIT) -> $LEDGER"
