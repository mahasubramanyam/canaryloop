"""HTTP routes: UI, health/readiness, API, and Prometheus metrics."""

import random
import time

from flask import Blueprint, Response, current_app, jsonify, render_template, request

from . import metrics, store

bp = Blueprint("main", __name__)


@bp.before_request
def _start_timer():
    request._t0 = time.perf_counter()


@bp.after_request
def _observe(response):
    duration = time.perf_counter() - getattr(request, "_t0", time.perf_counter())
    metrics.observe(response.status_code, duration)
    return response


@bp.get("/__debug_path")
def debug_path():
    """Diagnostic: shows exactly which path/URL Flask received."""
    return jsonify(path=request.path, full_path=request.full_path, script_root=request.script_root)


def _recovered_path():
    """Original URL path, from headers Vercel forwards on rewrites."""
    for key in ("HTTP_X_ORIGINAL_URL", "HTTP_X_REWRITE_URL", "HTTP_X_FORWARDED_URI"):
        raw = (request.environ.get(key) or "").split("?", 1)[0].strip()
        if raw:
            return raw if raw.startswith("/") else "/" + raw
    return None


@bp.get("/")
def index():
    # Vercel fallback: if the original path was collapsed to the function
    # file, recover it from forwarded headers and re-dispatch.
    recovered = _recovered_path()
    if recovered and recovered not in ("/", "/api/index.py", "/api/index"):
        from flask import redirect

        return redirect(recovered, code=307)
    return render_template("index.html", items=store.list_items())


@bp.get("/healthz")
def healthz():
    """Liveness probe endpoint (must stay cheap; no downstream calls)."""
    return jsonify(status="ok")


@bp.get("/readyz")
def readyz():
    """Readiness probe endpoint."""
    return jsonify(status="ready", version=current_app.config["VERSION"])


@bp.get("/version")
def version():
    return jsonify(
        version=current_app.config["VERSION"],
        commit=current_app.config["COMMIT"],
        environment=current_app.config["ENVIRONMENT"],
    )


@bp.get("/api/items")
def api_list_items():
    return jsonify(items=store.list_items())


@bp.post("/api/items")
def api_create_item():
    payload = request.get_json(silent=True) or {}
    name = (payload.get("name") or "").strip()
    if not name:
        return jsonify(error="name is required"), 400
    item = store.create_item(name, payload.get("channel", "stable"))
    return jsonify(item=item), 201


@bp.delete("/api/items/<int:item_id>")
def api_delete_item(item_id):
    if not store.delete_item(item_id):
        return jsonify(error="not found"), 404
    return jsonify(deleted=item_id)


@bp.get("/work")
def work():
    """Demo workload endpoint.

    CANARYLOOP_SIMULATE_ERROR_RATE>0 makes a matching fraction of requests
    fail, so the canary analysis gate can be seen failing locally.
    """
    rate = float(current_app.config.get("SIMULATE_ERROR_RATE", 0) or 0)
    if rate > 0 and random.random() < rate:
        return jsonify(error="simulated canary failure"), 500
    return jsonify(ok=True, echoed=request.args.get("q", ""))


@bp.get("/metrics")
def metrics_endpoint():
    return Response(metrics.render(), mimetype="text/plain; version=0.0.4")
