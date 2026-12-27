FROM python:3.13-slim-bookworm

WORKDIR /app
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

RUN pip install --no-cache-dir uv==0.14.0 \
    && useradd --create-home reviewpilot \
    && chown reviewpilot:reviewpilot /app
USER reviewpilot

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-cache

COPY --chown=reviewpilot:reviewpilot . .
# Windows build contexts can mark every source file as executable.
RUN find app migrations tests -type f -exec chmod 644 {} +

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port 8000"]
