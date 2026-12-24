# 🐤 CanaryLoop — Autonomous Release Orchestration Platform

> **Project 1** from the *Three Core DevOps Projects Blueprint* — a closed-loop software
> delivery system that takes code from commit to progressive production rollout, validates
> UI/API quality automatically, enforces governance gates, and executes safe rollbacks
> without manual SSH intervention.

```
git push ──▶ Jenkins (build · test · scan · Selenium gate)
                │
                ├─▶ VM targets:     Ansible rolling deploy (drain → sync → restart → health-check)
                │
                └─▶ Kubernetes:    Jenkins bumps image tag in GitOps config
                                        │
                                   ArgoCD syncs ──▶ Argo Rollout canary 10% → 30% → 60% → 100%
                                        │                      │
                                        │              Prometheus gates (error rate / latency)
                                        └─▶ breach ──▶ auto-rollback + release ledger entry
```

## Repo layout (blueprint → this repo)

| Blueprint | Here |
|---|---|
| `app/` microservice + frontend | `app/canaryloop/` (Flask API + UI), `app/static/`, `app/templates/` |
| `tests/selenium/` | `tests/selenium/` — headless UI regression suite |
| `ansible/` VM/staging playbooks | `ansible/` — `deploy-vm.yml`, inventory, `deploy_service` role |
| `k8s/` base + overlays | `k8s/base/`, `k8s/overlays/{staging,prod}/` |
| `k8s/argo-rollout.yaml` | `k8s/base/rollout.yaml` (progressive canary + analysis template) |
| `policies/` OPA/Kyverno | `policies/kyverno/`, `policies/opa/` |
| `Jenkinsfile` | `Jenkinsfile` — build → test → scan → Selenium → GitOps promotion |
| *(steps 5–6: gates + ledger)* | `monitoring/`, `scripts/rollback.sh`, `scripts/release-ledger.sh` |

## The mechanism, step by step

1. **Source trigger** — push to Git; webhook fires the Jenkins multibranch pipeline. Branch protection (ruleset in `docs/`) requires PR checks + signed commits.
2. **Build, scan & containerize** — unit tests, multi-stage Docker build tagged with commit SHA **and digest**, Trivy CVE/secret scan, push immutable image.
3. **Quality gates** — ephemeral staging service spins up; the Selenium suite runs critical user journeys. Any failure blocks promotion.
4. **Hybrid delivery** — Ansible rolls the service across VM targets in serial batches; for Kubernetes, Jenkins only updates the image tag in GitOps config — CI never runs `kubectl apply`.
5. **GitOps + progressive rollout** — ArgoCD syncs the diff; Kyverno admission enforces non-root / approved-registry / resource-limit policies; Argo Rollouts shifts traffic 10→30→60→100% while Prometheus queries error-rate, latency and version/health metrics.
6. **Auto-rollback & audit** — a breached AnalysisRun halts promotion and rolls back; every release event is appended to an immutable ledger (`release-ledger.jsonl`).

## Quick start (local demo — no cluster needed)

```powershell
pip install -r requirements.txt
python -m pytest tests/unit -q          # unit tests
python run.py                            # http://127.0.0.1:5000
```

Or with Docker:

```powershell
docker build -t canaryloop:local .
docker run --rm -p 5000:5000 canaryloop:local
```

Full walkthroughs: [Local demo](docs/local-demo.md) ·
[VM deploy (Ansible)](docs/vm-deploy.md) ·
[Kubernetes + ArgoCD/Argo Rollouts](docs/kubernetes.md) ·
[Rollback & release ledger](docs/rollback-and-ledger.md) ·
[Blueprint mapping](docs/blueprint-mapping.md)

## Project status

Built milestone-by-milestone, each step committed separately in git — see `git log --oneline`.
