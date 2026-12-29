import re
from dataclasses import dataclass

# Match the raw input so URL normalization cannot hide control characters,
# credentials, encoded separators or extra path components.
_PULL_REQUEST_URL = re.compile(
    r"(?i:https://github\.com)/"
    r"(?P<owner>[A-Za-z0-9][A-Za-z0-9-]{0,38})/"
    r"(?P<repository>[A-Za-z0-9._-]{1,100})/"
    r"pull/(?P<number>[1-9][0-9]{0,9})",
    re.ASCII,
)
_MAX_PULL_NUMBER = 2_147_483_647  # reviews.pull_number is a PostgreSQL INTEGER.


@dataclass(frozen=True)
class PullRequestRef:
    owner: str
    repository: str
    pr_number: int


def parse_pull_request_url(url: str) -> PullRequestRef | None:
    """Extract identifiers from a canonical GitHub PR link without fetching it."""
    match = _PULL_REQUEST_URL.fullmatch(url)
    if match is None:
        return None

    owner = match["owner"]
    if owner.endswith("-") or "--" in owner:
        return None

    repository = match["repository"]
    if repository in {".", ".."}:
        return None

    number = int(match["number"])
    if number > _MAX_PULL_NUMBER:
        return None

    return PullRequestRef(owner=owner, repository=repository, pr_number=number)
