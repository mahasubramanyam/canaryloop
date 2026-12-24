# Kubernetes delivery (GitOps + Argo Rollouts, blueprint steps 4b–5)

## Prerequisites on the cluster

- ArgoCD, Argo Rollouts controller (+ Prometheus metrics provider plugin)
- Kyverno (optional but recommended) applying `policies/kyverno/`
- Prometheus scraping `/metrics` (Service annotations already set)

## Deploy

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply -n argocd -f k8s/argocd/application.yaml   # set repoURL first!
kubectl -n argocd get application canaryloop-prod
```

ArgoCD syncs `k8s/overlays/prod` (automated prune + self-heal). Jenkins never
runs `kubectl apply` — it only commits the new image digest to the overlay's
`images:` block via `scripts/bump-image.sh`; ArgoCD reconciles.

## Progressive rollout

`k8s/base/rollout.yaml` shifts traffic **10% → 30% → 60% → 100%**, pausing
60s at each step for the `canaryloop-success-rate` AnalysisRun (Prometheus:
success-rate ≥ 95%, p95 latency < 2s). A failed analysis aborts promotion;
traffic stays on the stable ReplicaSet — see `docs/rollback-and-ledger.md`.

## Validate manifests locally

```bash
kubectl apply --dry-run=client -k k8s/overlays/prod   # needs a cluster/kubectl
conftest test k8s/base -p policies/opa                 # OPA policy checks
```
