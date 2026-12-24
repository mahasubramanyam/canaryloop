#!/usr/bin/env bash
# Automated rollback (blueprint step 6).
#
# Kubernetes path: revert the GitOps image tag to the previous digest and let
# ArgoCD/Argo Rollouts reconcile (preferred, auditable). The rollout abort is
# the fast path when a canary is mid-promotion.
#
# Usage:
#   scripts/rollback.sh rollout <namespace> <rollout-name>
#   scripts/rollback.sh gitops  <workdir> <previous-image-ref> <commit>
set -euo pipefail

MODE="${1:?mode required (rollout|gitops)}"

case "$MODE" in
  rollout)
    NS="${2:?namespace required}"
    NAME="${3:?rollout name required}"
    echo "Aborting canary rollout $NAME in $NS and restoring stable..."
    kubectl argo rollouts abort rollout/"$NAME" -n "$NS"
    kubectl argo rollouts undo rollout/"$NAME" -n "$NS" || true
    kubectl argo rollouts status rollout/"$NAME" -n "$NS"
    ;;
  gitops)
    WORKDIR="${2:?workdir required}"
    PREV_IMAGE="${3:?previous image-ref required}"
    COMMIT="${4:-unknown}"
    scripts/bump-image.sh "$WORKDIR" "$PREV_IMAGE"
    (cd "$WORKDIR" \
      && git add k8s/ \
      && git commit -m "rollback(gitops): revert to ${PREV_IMAGE} (from ${COMMIT})" \
      && git push)
    echo "GitOps reverted to $PREV_IMAGE — ArgoCD will reconcile."
    ;;
  *)
    echo "unknown mode: $MODE (use rollout|gitops)" >&2; exit 1 ;;
esac

# Record the incident in the immutable ledger.
IMAGE_REF="${3:-${PREV_IMAGE:-manual-rollback}}"
COMMIT="${4:-${COMMIT:-unknown}}"
scripts/release-ledger.sh rolled-back "$IMAGE_REF" "$COMMIT" || true
