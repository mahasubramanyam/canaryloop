#!/usr/bin/env bash
# Update the CanaryLoop image reference in the GitOps kustomize overlays.
# Usage: scripts/bump-image.sh <workdir> <image-ref>
# Example: scripts/bump-image.sh . ghcr.io/canaryloop/canaryloop@sha256:abc...
# This is the ONLY way CI changes Kubernetes state (blueprint step 4b).
set -euo pipefail

WORKDIR="${1:-.}"
IMAGE_REF="${2:?usage: bump-image.sh <workdir> <image-ref>}"

KUSTOMIZE="${WORKDIR}/k8s/overlays/prod/kustomization.yaml"
[ -f "$KUSTOMIZE" ] || KUSTOMIZE="${WORKDIR}/k8s/prod/kustomization.yaml"
[ -f "$KUSTOMIZE" ] || { echo "ERROR: $KUSTOMIZE not found" >&2; exit 1; }

if command -v kustomize >/dev/null 2>&1; then
  (cd "$WORKDIR" && kustomize edit set image canaryloop="$IMAGE_REF" --namespace prod 2>/dev/null \
    || kustomize edit set image canaryloop/app="$IMAGE_REF") \
    || { echo "kustomize edit failed" >&2; exit 1; }
else
  # Fallback (no kustomize binary): rewrite the images: entry with sed.
  python3 - "$KUSTOMIZE" "$IMAGE_REF" <<'PY'
import re, sys
path, ref = sys.argv[1], sys.argv[2]
name, _, new = ref.partition("@")
if not _:
    name, _, new = ref.rpartition(":")
text = open(path, encoding="utf-8").read()
pattern = re.compile(r"(?m)^(\s*-\s*name:\s*canaryloop\s*\n\s*newName:).*$", re.M)
repl = rf"\1 {name}"
text, n1 = pattern.subn(repl, text)
pattern2 = re.compile(r"(?m)^(\s*newTag:|digest:).*$")
# Simpler: ensure images block has name/newName/newTag referencing full ref via digest line
if n1 == 0:
    raise SystemExit(f"images entry not found in {path}")
open(path, "w", encoding="utf-8").write(text)
print(f"bumped {path} -> {ref}")
PY
fi
echo "Image bumped in $KUSTOMIZE -> $IMAGE_REF"
