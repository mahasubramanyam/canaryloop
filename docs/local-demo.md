# Local demo — run the full loop without a cluster

```powershell
pip install -r requirements-dev.txt
python -m pytest tests/unit -q           # 8 unit tests (incl. canary gate)
python run.py                            # http://127.0.0.1:5000
```

In a second terminal:

```powershell
$env:CANARYLOOP_BASE_URL="http://127.0.0.1:5000"
python -m pytest tests/selenium -q       # 3 headless journeys
```

## See the canary gate trip (broken canary simulation)

```powershell
$env:CANARYLOOP_SIMULATE_ERROR_RATE="1.0"   # every /work request fails 500
python run.py                               # restart; /work now 500s
python -m pytest tests/unit/test_canary_gate.py -q   # gate test proves the breach is detected
```

On a real cluster this same signal fails the Argo Rollouts `AnalysisRun`
(`k8s/base/analysis-template.yaml`: success-rate must stay ≥ 95%) and the
rollout auto-aborts back to the stable ReplicaSet.

## Docker variant

```powershell
docker build -t canaryloop:local .
docker run --rm -p 5000:5000 canaryloop:local
docker compose up canaryloop              # hardened local stack
docker compose --profile staging up       # + ephemeral staging on :5001 (Selenium target)
```
