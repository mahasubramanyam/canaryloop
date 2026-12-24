"""Vercel serverless entrypoint (temporary routing diagnostic)."""

import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

_flask_app = create_app()
_FUNCTION_PREFIXES = ("/api/index.py", "/api/index")


def app(environ, start_response):
    if "debug=1" in environ.get("QUERY_STRING", ""):
        body = json.dumps(
            {k: str(v) for k, v in sorted(environ.items())}, indent=2
        ).encode()
        start_response("200 OK", [("Content-Type", "application/json")])
        return [body]

    script_name = environ.get("SCRIPT_NAME", "") or ""
    for prefix in _FUNCTION_PREFIXES:
        if script_name == prefix or script_name.startswith(prefix + "/"):
            environ["SCRIPT_NAME"] = ""
            break

    path = environ.get("PATH_INFO", "") or ""
    for prefix in _FUNCTION_PREFIXES:
        if path == prefix:
            environ["PATH_INFO"] = "/"
            break
        if path.startswith(prefix + "/"):
            environ["PATH_INFO"] = path[len(prefix):]
            break

    return _flask_app(environ, start_response)
