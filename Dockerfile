# syntax=docker/dockerfile:1
# CanaryLoop — multi-stage build: deps in builder, tiny runtime image, non-root.
# Images are tagged by CI with commit SHA + digest (immutable promotion).

FROM python:3.12-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

FROM python:3.12-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=5000 \
    PATH=/install/bin:$PATH \
    PYTHONPATH=/app
WORKDIR /app

COPY --from=builder /install /install
COPY app/ ./

# Non-root user (Kyverno policy also enforces runAsNonRoot at admission)
RUN useradd --create-home --uid 10001 canaryloop \
    && chown -R canaryloop:canaryloop /app /install
USER 10001

EXPOSE 5000
HEALTHCHECK --interval=15s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:5000/healthz', timeout=2)"

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--threads", "4", "--timeout", "60", "cli:app"]
