"""Vercel serverless entrypoint (temporary routing diagnostic build)."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

_flask_app = create_app()


def app(environ, start_response):
    # TEMP DEBUG: dump WSGI environ so we can see what path Vercel passes.
    if environ.get("PATH_INFO", "").rstrip("/").endswith("__debug_path"):
        body = json.dumps({k: str(v) for k, v in environ.items()}, indent=2).encode()
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body]
    return _flask_app(environ, start_response)
