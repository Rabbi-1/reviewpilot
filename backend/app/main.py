from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from redis import Redis
from redis.backoff import NoBackoff
from redis.retry import Retry
from sqlalchemy import create_engine

from app.api import health, pull_requests, reviews
from app.config import database_url, redis_url

API_PREFIX = "/api/v1"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    # Both pools open connections lazily, so liveness is independent of the stores.
    engine = create_engine(
        database_url(),
        connect_args={"connect_timeout": 2},
        pool_timeout=2,
        pool_pre_ping=True,
    )
    try:
        with Redis.from_url(
            redis_url(),
            socket_connect_timeout=2,
            socket_timeout=2,
            retry=Retry(NoBackoff(), 0),
        ) as redis:
            app.state.database = engine
            app.state.redis = redis
            yield
    finally:
        engine.dispose()


app = FastAPI(
    title="ReviewPilot API",
    lifespan=lifespan,
    docs_url=f"{API_PREFIX}/docs",
    openapi_url=f"{API_PREFIX}/openapi.json",
    swagger_ui_oauth2_redirect_url=None,
    redoc_url=None,
)
app.include_router(health.router, prefix=API_PREFIX)
app.include_router(pull_requests.router, prefix=API_PREFIX)
app.include_router(reviews.router, prefix=API_PREFIX)
