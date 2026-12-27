from fastapi import APIRouter, Request, Response, status
from redis import Redis
from redis.exceptions import RedisError
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    """Check that the API is responding without contacting external services."""
    return {"status": "ok"}


@router.get("/ready", responses={503: {"description": "A data store is unavailable"}})
def ready(request: Request, response: Response) -> dict[str, str]:
    """Check both stores without exposing driver errors or credentials."""
    database: Engine = request.app.state.database
    redis: Redis = request.app.state.redis
    checks = {"postgres": "unavailable", "redis": "unavailable"}
    try:
        with database.connect() as connection:
            if connection.scalar(text("SELECT 1")) == 1:
                checks["postgres"] = "ok"
    except SQLAlchemyError:
        pass

    try:
        if redis.ping():
            checks["redis"] = "ok"
    except RedisError:
        pass

    if "unavailable" in checks.values():
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    return checks
