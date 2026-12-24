"""WSGI entrypoint: `python -m app.cli` or `gunicorn app.cli:app`."""

from canaryloop import create_app

app = create_app()

if __name__ == "__main__":
    import os

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG") == "1",
    )
