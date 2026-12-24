"""Vercel serverless entrypoint.

Vercel's Python runtime imports this module and calls `app` as a WSGI app
for every request (see vercel.json rewrites). Reuses the exact same Flask
application that runs under Docker/gunicorn locally — no code divergence.

Note: the in-memory item store resets when the serverless instance recycles,
which is fine for a live demo; production persistence belongs in a database.
"""

import os
import sys

# app/ contains the `canaryloop` package and `cli.py` (mirrors PYTHONPATH=/app in Docker)
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

app = create_app()
