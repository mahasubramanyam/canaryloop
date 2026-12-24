import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "app"))

from canaryloop import create_app  # noqa: E402


@pytest.fixture()
def client():
    app = create_app({"TESTING": True, "VERSION": "test-1.0", "COMMIT": "abc123"})
    return app.test_client()
