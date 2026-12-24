"""Local dev entrypoint: `python run.py` → http://127.0.0.1:5000"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

from canaryloop import create_app  # noqa: E402

app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")), debug=True)
