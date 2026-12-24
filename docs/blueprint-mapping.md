# Blueprint → implementation mapping (Project 1)

Source: `uploads/Three Core DevOps Projects Blueprint.pdf`, Project 1 —
*Autonomous Release Orchestration Platform*.

| # | Blueprint step | Implemented in | Commit stage |
|---|---|---|---|
| 1 | Source trigger & branch hygiene — Jenkins multibranch pipeline, PR checks, signed commits | `Jenkinsfile`, `.github/BRANCH_PROTECTION.md` | Jenkins |
| 2 | Build, scan & containerize — multi-stage Docker, SHA+digest tag, CVE/secret scan | `Dockerfile`, `docker-compose.yml`, Trivy stage in `Jenkinsfile` | Docker |
| 3 | Automated quality gates — ephemeral staging, Selenium blocks promotion | `tests/selenium/`, Jenkins `Selenium Gate` stage | Selenium |
| 4a | Hybrid delivery (VM) — Ansible serial rolling deploy, drain, env sync, systemd restart, health verify | `ansible/deploy-vm.yml`, `ansible/roles/deploy_service/` | Ansible |
| 4b | Hybrid delivery (K8s) — Jenkins updates GitOps image tag only, never `kubectl apply` | `Jenkinsfile` *Promote via GitOps* stage, `scripts/bump-image.sh` | K8s/GitOps |
| 5 | GitOps reconciliation & progressive rollout — ArgoCD, Kyverno admission, canary 10/30/60/100%, Prometheus error/latency gates | `k8s/base/rollout.yaml`, `k8s/base/analysis-template.yaml`, `k8s/argocd/application.yaml`, `policies/kyverno/` | K8s |
| 6 | Automated rollback & audit trail — halt, revert GitOps manifest, immutable ledger | `scripts/rollback.sh`, `scripts/release-ledger.sh`, `monitoring/alerts.yml` | Policies/rollback |

## Honest scope notes (local lab)

- ArgoCD, Argo Rollouts, Kyverno and Jenkins are provided as **declarative configuration**
  meant for a real cluster/VM; they are validated locally for YAML syntax and structure.
- The application, unit tests, Docker image and Selenium suite run **fully locally**
  (`docs/local-demo.md`).
- This matches the blueprint's own lab tip: containerized/VM targets in a single local lab
  rather than multi-region HA on day one.
