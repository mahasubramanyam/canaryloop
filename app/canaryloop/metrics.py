"""Minimal Prometheus text-format metrics (no extra dependency).

Argo Rollouts analysis + Prometheus alerts scrape these:
- canaryloop_http_requests_total{status="2xx"|"5xx"|...}
- canaryloop_http_request_duration_seconds_bucket (histogram, simplified)
"""

import threading
import time
from collections import Counter

_lock = threading.Lock()
_status_counts = Counter()
_duration_buckets = Counter()  # le -> count
_BUCKETS = [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, float("inf")]


def observe(status_code, duration_seconds):
    with _lock:
        _status_counts[str(status_code)] += 1
        for le in _BUCKETS:
            if duration_seconds <= le:
                _duration_buckets[le] += 1


class timer:
    """Context manager measuring wall time."""

    def __enter__(self):
        self._t0 = time.perf_counter()
        return self

    def __exit__(self, *exc):
        self.duration = time.perf_counter() - self._t0
        return False


def render():
    lines = [
        "# HELP canaryloop_http_requests_total Total HTTP requests by status code.",
        "# TYPE canaryloop_http_requests_total counter",
    ]
    with _lock:
        for status, count in sorted(_status_counts.items()):
            lines.append(f'canaryloop_http_requests_total{{status="{status}"}} {count}')
        lines += [
            "# HELP canaryloop_http_request_duration_seconds HTTP request latency.",
            "# TYPE canaryloop_http_request_duration_seconds histogram",
        ]
        for le in _BUCKETS:
            label = "+Inf" if le == float("inf") else str(le)
            lines.append(
                f'canaryloop_http_request_duration_seconds_bucket{{le="{label}"}} {_duration_buckets[le]}'
            )
    return "\n".join(lines) + "\n"
