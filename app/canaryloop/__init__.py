"""CanaryLoop application factory."""

import os

from flask import Flask

from .routes import bp


def create_app(config=None):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.update(
        VERSION=os.environ.get("CANARYLOOP_VERSION", "0.1.0"),
        COMMIT=os.environ.get("CANARYLOOP_COMMIT", "local"),
        ENVIRONMENT=os.environ.get("CANARYLOOP_ENV", "local"),
        # Fraction of /work requests forced to fail (chaos/canary demo knob).
        SIMULATE_ERROR_RATE=float(os.environ.get("CANARYLOOP_SIMULATE_ERROR_RATE", "0")),
    )
    if config:
        app.config.update(config)
    app.register_blueprint(bp)
    return app


__all__ = ["create_app"]
