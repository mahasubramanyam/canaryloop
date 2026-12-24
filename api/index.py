"""Vercel serverless entrypoint (temporary routing diagnostic build)."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

_flask_app = create_app()


def app(environ, start_response):
    # TEMP DEBUG: dump WSGI environ so we can see what path Vercel passes.
    _p = environ.get("PATH_INFO", "")
    if _p.rstrip("/").endswith("__debug_path") or _p in ("/api/index.py", "/api/index"):
        body = json.dumps({k: str(v) for k, v in environ.items()}, indent=2).encode()
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body]
    return _flask_app(environ, start_response)
