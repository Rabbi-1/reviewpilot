from fastapi import FastAPI

from app.api import health

API_PREFIX = "/api/v1"

app = FastAPI(
    title="ReviewPilot API",
    docs_url=f"{API_PREFIX}/docs",
    openapi_url=f"{API_PREFIX}/openapi.json",
    swagger_ui_oauth2_redirect_url=None,
    redoc_url=None,
)
app.include_router(health.router, prefix=API_PREFIX)
