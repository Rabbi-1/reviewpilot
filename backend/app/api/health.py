from fastapi import APIRouter

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    """Check that the API is responding without contacting external services."""
    return {"status": "ok"}
