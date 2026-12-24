"""Legacy Vercel /api function fallback.

The primary deployment path is the root Flask preset (`app.py` + vercel.json
framework: flask), which receives all requests natively. This file exists
only so direct hits to /api (or an older cached rewrite) still delegate to
the same Flask app instead of 404ing at the edge.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from canaryloop import create_app  # noqa: E402

app = create_app()
