from typing import Annotated

from fastapi import APIRouter, Body
from fastapi.exceptions import RequestValidationError

from app.github import PullRequestRef, parse_pull_request_url

router = APIRouter()


@router.post("/pull-requests/validate")
async def validate_pull_request_url(
    url: Annotated[str, Body(embed=True)],
) -> PullRequestRef:
    """Check URL syntax without contacting GitHub or starting a review."""
    ref = parse_pull_request_url(url)
    if ref is None:
        # Keep the standard 422 format without echoing potentially sensitive URLs.
        raise RequestValidationError(
            [
                {
                    "loc": ["body", "url"],
                    "type": "value_error",
                    "msg": "Use https://github.com/<owner>/<repo>/pull/<number>.",
                }
            ]
        )
    return ref
