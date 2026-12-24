# 🐤 CanaryLoop — Autonomous Release Orchestration Platform

> **Project 1** from the *Three Core DevOps Projects Blueprint* — a closed-loop software
> delivery system that takes code from commit to progressive production rollout, validates
> UI/API quality automatically, enforces governance gates, and executes safe rollbacks
> without manual SSH intervention.

**🌐 Live demo:** [canaryloop.vercel.app](https://canaryloop.vercel.app/) — the Flask app running on Vercel.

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

---

## 🗺️ Architecture & Flowchart

### End-to-end flow

```mermaid
flowchart TD
    DEV[👨‍💻 Developer<br/>git push / PR] --> GH[GitHub<br/>branch protection:<br/>PR checks + signed commits]
    GH -->|webhook| JEN[Jenkins Pipeline]

    subgraph CI[CI — Jenkinsfile stages]
        direction LR
        T1[Checkout] --> T2[Unit Tests<br/>pytest tests/unit]
        T2 --> T3[Docker Build<br/>multi-stage, SHA + digest tag]
        T3 --> T4[Trivy Scan<br/>CVE + secret gate]
        T4 --> T5["Selenium Gate<br/>ephemeral staging<br/>critical journeys"]
        T5 -->|pass| T6[Promote via GitOps<br/>bump image digest only]
    end
    JEN --> CI
    T5 -->|fail| BLOCK[⛔ Promotion blocked<br/>red report archived]
    T6 --> GITOPS[(GitOps config repo<br/>k8s/overlays/prod)]

    GITOPS --> ARGO[ArgoCD<br/>automated sync · prune · self-heal]
    ARGO --> POLICY{Kyverno / OPA<br/>admission policies}
    POLICY -->|deny: root / no limits /<br/>unapproved registry / privileged| DENY[❌ Pod rejected]
    POLICY -->|allow| ROLLOUT[Argo Rollout<br/>progressive canary]

    subgraph K8S[Kubernetes cluster]
        direction TB
        CAN[Canary ReplicaSet<br/>10% → 30% → 60% → 100%]
        STABLE[Stable ReplicaSet<br/>known-good version]
        SVC[Services:<br/>canaryloop · -stable · -canary]
        HPA[HPA 2–10 replicas<br/>CPU 70%]
        CAN --> SVC
        STABLE --> SVC
        HPA -.-> CAN
        HPA -.-> STABLE
    end
    ROLLOUT --> K8S

    PROM[Prometheus<br/>scrapes /metrics] --> ANALYSIS{AnalysisTemplate<br/>success-rate ≥ 95%<br/>p95 latency < 2s}
    ANALYSIS -->|pass at each step| PROMOTE[✅ Traffic promoted<br/>10 → 30 → 60 → 100%]
    ANALYSIS -->|breach| ABORT[⏪ Auto-rollback<br/>stable traffic untouched<br/>+ ledger entry]

    ANS[Ansible rolling deploy<br/>serial: drain → sync → restart → /healthz]
    ANS --> VM[Legacy / edge VMs<br/>systemd + Docker]
    T6 -.->|DEPLOY_VM=true| ANS

    LEDGER[(release-ledger.jsonl<br/>immutable audit trail)]
    T6 --> LEDGER
    ABORT --> LEDGER

    USER[🌐 Users] -->|Vercel live demo<br/>or cluster Service| APP[CanaryLoop Flask app<br/>UI · /healthz · /readyz · /metrics · /work]
    APP -.-> PROM
```

### Sequence — one release, start to finish

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant GH as GitHub
    participant JK as Jenkins
    participant Reg as Registry
    participant Stg as Ephemeral Staging
    participant GitOps as GitOps Repo
    participant CD as ArgoCD
    participant Roll as Argo Rollouts
    participant Prom as Prometheus

    Dev->>GH: push commit (signed)
    GH->>JK: webhook → multibranch pipeline
    JK->>JK: unit tests (fail-fast)
    JK->>Reg: build image, tag SHA, push by digest
    JK->>Reg: Trivy scan (CRITICAL/HIGH blocks)
    JK->>Stg: run image on :5001
    JK->>Stg: Selenium journeys (headless Chrome)
    alt Selenium fails
        JK-->>Dev: ❌ build red — promotion blocked
    else Selenium passes
        JK->>GitOps: commit new image digest
        GitOps->>CD: diff detected → sync
        CD->>Roll: apply Rollout (canary starts 10%)
        loop every canary step
            Roll->>Prom: query success-rate + p95 latency
            Prom-->>Roll: metrics
            alt gate breached
                Roll->>Roll: abort, traffic stays on stable ⏪
            end
        end
        Roll-->>CD: 100% promoted ✅
        CD->>JK: ledger entry "promoted"
    end
```

### Component map

| Layer | Component | Role | Where in this repo |
|---|---|---|---|
| Source | GitHub + branch protection | Trigger; PR checks + signed commits required | `.github/BRANCH_PROTECTION.md` |
| CI | Jenkins multibranch pipeline | Build → test → scan → E2E gate → promotion | `Jenkinsfile` |
| Build | Docker (multi-stage, non-root) | Small, reproducible image; SHA + digest pinned | `Dockerfile`, `docker-compose.yml` |
| Security | Trivy | CVE + secret scan gate before promotion | `trivy.yaml` |
| Quality | Selenium (headless Chrome) | Blocks broken UI releases before any traffic shift | `tests/selenium/` |
| Delivery (VM) | Ansible | Serial rolling deploy: drain → pull → env → restart → health-verify | `ansible/` |
| Delivery (K8s) | GitOps + ArgoCD | CI commits image changes; ArgoCD reconciles cluster (never `kubectl apply` from CI) | `k8s/argocd/`, `scripts/bump-image.sh` |
| Rollout | Argo Rollouts | Progressive canary 10→30→60→100% with analysis gates | `k8s/base/rollout.yaml`, `analysis-template.yaml` |
| Policy | Kyverno + OPA | Admission: non-root, resource limits, approved registry, no host namespaces | `policies/` |
| Observability | Prometheus + alerts | Scrapes `/metrics`; pages on error-rate/latency/down | `monitoring/alerts.yml`, `app/canaryloop/metrics.py` |
| Rollback | Argo abort / GitOps revert | Safe rollback without SSH; auditable | `scripts/rollback.sh` |
| Audit | Release ledger | Append-only JSONL record of every release event | `scripts/release-ledger.sh`, `release-ledger.sample.jsonl` |
| Live demo | Vercel (Flask preset) | Public serverless deployment of the same app | `app.py`, `vercel.json`, `api/index.py` |

---

## 🔁 How it works — the 6 blueprint steps

**1. Source trigger & branch hygiene** — A developer pushes to Git; a webhook fires the
Jenkins multibranch pipeline. Branch protection requires PR checks and signed commits.

**2. Build, scan & containerize** — Jenkins runs unit tests, builds a multi-stage Docker
image tagged with commit SHA **and digest**, scans layers for CVEs/secrets with Trivy
(fails on CRITICAL/HIGH), and pushes the immutable image to the registry.

**3. Automated quality & smoke gates** — An ephemeral staging service spins up from the
just-built image; Selenium executes critical user-journey checks against it. Failed
assertions **block promotion immediately** — the build goes red, nothing ships.

**4. Hybrid target delivery (VM + Kubernetes)**
- *Legacy/Edge VMs:* Ansible runs idempotent playbooks in serial batches — drain traffic
  (maintenance marker), sync env templates + systemd unit, restart, verify `/healthz`.
- *Kubernetes:* Jenkins updates **only** the image digest in the GitOps config. CI never
  runs `kubectl apply` directly.

**5. GitOps reconciliation & progressive rollout** — ArgoCD detects the Git diff, syncs
desired state, and enforces Kyverno admission policies (non-root containers, approved
registries, resource limits). Argo Rollouts shifts traffic **10% → 30% → 60% → 100%**,
pausing at each step while Prometheus gates on error rate and latency.

**6. Automated rollback & audit trail** — If burn-rate or synthetic checks breach limits,
the controller halts promotion, reverts to the stable version, posts an incident record,
and every event lands in the immutable release ledger (`release-ledger.jsonl`).

### The canary gates (what "healthy" means)

| Signal | Source | Gate |
|---|---|---|
| Success-rate (non-5xx ratio) | `canaryloop_http_requests_total` | ≥ 95% at every canary step |
| p95 latency | `canaryloop_http_request_duration_seconds_bucket` | < 2.0s |
| Rollout health | `/healthz`, `/readyz` probes | pods must pass readiness before traffic |
| Steady-state alerts | `monitoring/alerts.yml` | page if 5xx > 5% for 2m, p95 > 2s for 5m, or target down |

---

## 📁 Repo layout

```
canaryloop/
├── app.py                  # Vercel Flask-preset entrypoint (live demo)
├── api/index.py            # legacy Vercel function fallback (same app)
├── vercel.json             # framework: flask
├── run.py                  # local dev entrypoint
├── app/
│   ├── canaryloop/         #   Flask app: routes, store, metrics
│   ├── templates/          #   UI (release-item list + add/delete)
│   └── static/             #   CSS + JS
├── tests/
│   ├── unit/               #   pytest — API, CRUD, canary-gate logic (8 tests)
│   └── selenium/           #   headless UI regression journeys (3 tests)
├── Jenkinsfile             # CI: test → build → scan → Selenium → GitOps promote
├── Dockerfile              # multi-stage, non-root (uid 10001), HEALTHCHECK
├── docker-compose.yml      # app + optional staging profile (:5001)
├── trivy.yaml              # CVE/secret scan policy
├── ansible/                # VM delivery: deploy-vm.yml, inventory, deploy_service role
├── k8s/
│   ├── base/               # Rollout, Services, AnalysisTemplate, HPA, kustomization
│   ├── overlays/staging/   # 1 replica, staging env
│   ├── overlays/prod/      # prod — the images: block Jenkins bumps
│   └── argocd/             # ArgoCD Application (auto-sync, prune, self-heal)
├── policies/
│   ├── kyverno/            # admission: non-root, limits, registry, no host ns
│   └── opa/                # Conftest/Rego mirror for pre-promotion checks
├── monitoring/alerts.yml   # Prometheus burn-rate + latency + down alerts
├── scripts/
│   ├── bump-image.sh       # the ONLY way CI changes cluster state
│   ├── rollback.sh         # abort rollout / revert GitOps digest
│   ├── release-ledger.sh   # append-only audit records
│   └── demo.sh             # end-to-end local demo (healthy → broken canary)
└── docs/                   # runbooks: local demo, VM, K8s, rollback, blueprint map
```

*(Blueprint → repo mapping in detail: [docs/blueprint-mapping.md](docs/blueprint-mapping.md))*

---

## 🚀 Run it

### Live (Vercel)
[canaryloop.vercel.app](https://canaryloop.vercel.app/) — every push to `main` auto-deploys.
_(Demo note: the item list is in-memory and resets when the serverless instance recycles.)_

### Local (Python)

```powershell
pip install -r requirements-dev.txt
python -m pytest tests/unit -q          # 8 unit tests
python run.py                            # http://127.0.0.1:5000
```

### Local (Docker)

```powershell
docker build -t canaryloop:local .
docker run --rm -p 5000:5000 canaryloop:local
# or: docker compose up canaryloop      # hardened local stack
# or: docker compose --profile staging up   # + ephemeral staging on :5001
```

### End-to-end demo script

```bash
bash scripts/demo.sh
# unit tests → start healthy app → Selenium gate passes →
# simulate broken canary (CANARYLOOP_SIMULATE_ERROR_RATE=1.0) → gate trips
```

### API surface

| Endpoint | Purpose |
|---|---|
| `GET /` | UI — release-item list, add/delete |
| `GET /healthz` · `/readyz` | Liveness / readiness probes (k8s, Docker HEALTHCHECK) |
| `GET /version` | version, commit, environment |
| `GET/POST/DELETE /api/items` | item CRUD (validated input) |
| `GET /work?q=…` | demo workload; fails when `CANARYLOOP_SIMULATE_ERROR_RATE > 0` |
| `GET /metrics` | Prometheus text format (scraped by Prometheus / rollouts analysis) |

---

## 🧪 Testing & gates

| Suite | What it proves | Where |
|---|---|---|
| Unit (8) | health/version, CRUD + validation, metrics, canary error-rate gate fires on broken build | `tests/unit/` |
| Selenium (3) | home page + seed items, add→delete journey, health/version pages — headless Chrome | `tests/selenium/` |
| Trivy | no CRITICAL/HIGH CVEs or leaked secrets in the image | `trivy.yaml` |
| Policy (OPA/Kyverno) | non-root, limits, approved registry, no privileged/host access | `policies/` |

---

## 📜 Git history — one commit per step

Built milestone-by-milestone; every stage is its own commit (see `git log --oneline`):

`scaffold` → `app + UI + unit tests` → `Docker` → `Jenkins + GitOps promotion` →
`Selenium gate` → `Ansible VM deploy` → `K8s + Argo Rollouts canary` →
`policies + alerts + ledger` → `docs + demo` → `Vercel live deployment` (+ fixes)

---

## 📚 Docs

[Local demo](docs/local-demo.md) ·
[VM deploy (Ansible)](docs/vm-deploy.md) ·
[Kubernetes + ArgoCD/Argo Rollouts](docs/kubernetes.md) ·
[Rollback & release ledger](docs/rollback-and-ledger.md) ·
[Blueprint mapping](docs/blueprint-mapping.md)

## 🗂️ Where this sits in the 3-project blueprint

- **Project 7 — Declarative Infrastructure Delivery** builds/hardens the substrate (Terraform + Ansible/Puppet).
- **Project 1 — CanaryLoop (this repo)** ships software onto it safely (Git + Jenkins + Docker + Selenium + Ansible + Kubernetes/ArgoCD).
- **Project 6 — Unified Observability** proves it stays healthy and recovers fast (Prometheus/Grafana + Nagios + logs/traces).
