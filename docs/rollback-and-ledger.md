# Rollback & release ledger (blueprint step 6)

## Automatic path (in-cluster)

When the canary AnalysisRun breaches error-rate/latency thresholds, Argo
Rollouts aborts the promotion and stable traffic is untouched. No SSH, no
manual `kubectl` surgery.

## Manual / incident path

```bash
# Fast path: abort an in-flight canary and restore stable
scripts/rollback.sh rollout canaryloop canaryloop

# Auditable path: revert the GitOps image tag; ArgoCD reconciles
scripts/rollback.sh gitops . ghcr.io/canaryloop/canaryloop@sha256:<previous-digest> <bad-commit>
```

Both paths append a `rolled-back` record to the release ledger.

## Release ledger

Every promotion/rollback/failure appends one JSON line (immutable, append-only):

```bash
scripts/release-ledger.sh promoted ghcr.io/canaryloop/canaryloop@sha256:... <commit>
cat release-ledger.jsonl
```

Sample: `release-ledger.sample.jsonl`. Jenkins calls the ledger script in the
`Promote via GitOps` and failure post-steps.

## Alerts that trigger this

`monitoring/alerts.yml`: `CanaryLoopHighErrorRate` (>5% 5xx for 2m),
`CanaryLoopHighLatencyP95` (>2s for 5m), `CanaryLoopDown` — all link back here.
