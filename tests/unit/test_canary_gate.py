"""The canary error-rate gate must trip when the new version fails."""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "app"))

from canaryloop import create_app  # noqa: E402


def _error_rate(client, samples=60):
    failures = sum(1 for _ in range(samples) if client.get("/work").status_code >= 500)
    return failures / samples


def test_healthy_version_passes_gate():
    app = create_app({"TESTING": True, "SIMULATE_ERROR_RATE": 0})
    assert _error_rate(app.test_client()) < 0.05


def test_broken_canary_trips_gate():
    app = create_app({"TESTING": True, "SIMULATE_ERROR_RATE": 1.0})
    assert _error_rate(app.test_client()) > 0.05  # Argo Rollouts analysis would fail
