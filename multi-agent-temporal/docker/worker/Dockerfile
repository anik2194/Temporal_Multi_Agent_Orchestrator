FROM python:3.11-slim AS builder
WORKDIR /build
COPY requirements.txt ./
RUN python -m pip install --upgrade pip setuptools wheel
RUN pip wheel --wheel-dir /wheels -r requirements.txt

FROM python:3.11-slim AS runtime
ENV PYTHONUNBUFFERED=1
WORKDIR /app
RUN apt-get update \
    && apt-get install -y --no-install-recommends docker.io \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/sh appuser
COPY --from=builder /wheels /wheels
COPY . /app
RUN pip install --no-cache-dir --no-index --find-links=/wheels -r requirements.txt \
    && mkdir -p /app/traces \
    && chown -R appuser:appuser /app
# Docker socket access typically requires root or docker group membership.
USER root
CMD ["python", "-m", "worker.main"]
