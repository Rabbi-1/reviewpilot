from os import getenv

from sqlalchemy import URL


def database_url() -> URL:
    """Build the same connection URL for the application and Alembic."""
    return URL.create(
        "postgresql+psycopg",
        username=getenv("POSTGRES_USER"),
        password=getenv("POSTGRES_PASSWORD"),
        host=getenv("POSTGRES_HOST", "127.0.0.1"),
        port=int(getenv("POSTGRES_PORT", "5432")),
        database=getenv("POSTGRES_DB"),
    )


def redis_url() -> str:
    return getenv("REDIS_URL", "redis://127.0.0.1:6379/0")
