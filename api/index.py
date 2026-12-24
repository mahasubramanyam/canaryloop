"""Vercel serverless entrypoint (temporary routing diagnostic build)."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

_flask_app = create_app()


def app(environ, start_response):
    # TEMP DEBUG: ?debug=1 survives regardless of how Vercel mangles PATH_INFO.
    if "debug=1" in environ.get("QUERY_STRING", ""):
        body = json.dumps(
            {k: str(v) for k, v in sorted(environ.items())}, indent=2
        ).encode()
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body]
    return _flask_app(environ, start_response)
