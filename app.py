"""Vercel Flask framework-preset entrypoint (root).

With the Flask preset, Vercel routes *all* requests to this app natively —
no rewrite-to-file, so request paths arrive intact. This module simply
exposes the existing CanaryLoop Flask application.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

from canaryloop import create_app  # noqa: E402

app = create_app()
