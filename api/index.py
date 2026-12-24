"""Vercel serverless entrypoint.

Vercel rewrites all traffic to this function (vercel.json). Under a rewrite,
Vercel may hand the WSGI app a SCRIPT_NAME/PATH_INFO based on the destination
(/api/index.py) instead of the original URL, which makes Flask look for
/api/index.py/healthz and 404 every route. Normalize the environ here:
strip the function prefix and clear SCRIPT_NAME so Flask sees the real path.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

_flask_app = create_app()

_FUNCTION_PREFIXES = ("/api/index.py", "/api/index")


def app(environ, start_response):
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
