# TrackProof — self-hosted MCP server (Streamable HTTP)
FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/data \
    TRACKPROOF_TRANSPORT=http \
    TRACKPROOF_HOST=0.0.0.0 \
    TRACKPROOF_PORT=8000

RUN pip install --no-cache-dir uv

WORKDIR /app
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
RUN uv sync --locked --no-dev --no-editable && \
    useradd --create-home --home-dir /data --shell /usr/sbin/nologin trackproof && \
    mkdir -p /data/.trackproof && chown -R trackproof:trackproof /data /app

USER trackproof
EXPOSE 8000
VOLUME ["/data/.trackproof"]

# HTTP transport has no built-in auth: mount your config under
# /data/.trackproof and put an authenticating reverse proxy in front.
ENTRYPOINT ["/app/.venv/bin/trackproof", "serve", "--transport", "http", "--host", "0.0.0.0", "--port", "8000"]
