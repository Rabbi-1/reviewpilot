import pytest
from fastapi.testclient import TestClient

VALIDATE = "/api/v1/pull-requests/validate"


@pytest.mark.parametrize(
    ("url", "owner", "repository", "pr_number"),
    [
        ("https://github.com/facebook/react/pull/12345", "facebook", "react", 12345),
        (
            "https://github.com/Rabbi-1/Review_Pilot.js/pull/9",
            "Rabbi-1",
            "Review_Pilot.js",
            9,
        ),
        ("HTTPS://GITHUB.COM/a/.github/pull/1", "a", ".github", 1),
        ("https://github.com/a/b/pull/2147483647", "a", "b", 2_147_483_647),
    ],
)
def test_validate_pull_request(
    client: TestClient, url: str, owner: str, repository: str, pr_number: int
) -> None:
    response = client.post(VALIDATE, json={"url": url})

    assert response.status_code == 200
    assert response.json() == {
        "owner": owner,
        "repository": repository,
        "pr_number": pr_number,
    }


@pytest.mark.parametrize(
    "url",
    [
        "",
        "http://github.com/a/b/pull/1",
        "https://example.org/a/b/pull/1",
        "https://github.com.example.org/a/b/pull/1",
        "https://github.com@example.org/a/b/pull/1",
        "https://user:secret@github.com/a/b/pull/1",
        "https://github.com:443/a/b/pull/1",
        "https://git\nhub.com/a/b/pull/1",
        "https://github.com/a/b/pull/1\n",
        "https://github.com//b/pull/1",
        "https://github.com/a//pull/1",
        "https://github.com/-a/b/pull/1",
        "https://github.com/a-/b/pull/1",
        "https://github.com/a--b/c/pull/1",
        "https://github.com/" + "a" * 40 + "/b/pull/1",
        "https://github.com/a/" + "b" * 101 + "/pull/1",
        "https://github.com/a/./pull/1",
        "https://github.com/a/../pull/1",
        "https://github.com/a/b%2Fc/pull/1",
        "https://github.com/a/b/issues/1",
        "https://github.com/a/b/pull/1/",
        "https://github.com/a/b/pull/1/files",
        "https://github.com/a/b/pull/1?token=secret",
        "https://github.com/a/b/pull/1#discussion",
        "https://github.com/a/b/pull/",
        "https://github.com/a/b/pull/0",
        "https://github.com/a/b/pull/01",
        "https://github.com/a/b/pull/-1",
        "https://github.com/a/b/pull/1.5",
        "https://github.com/a/b/pull/abc",
        "https://github.com/a/b/pull/1\u0662",
        "https://github.com/a/b/pull/2147483648",
        pytest.param("https://github.com/a/b/pull/" + "9" * 5000, id="oversize-number"),
    ],
)
def test_reject_invalid_url_without_echoing_it(client: TestClient, url: str) -> None:
    response = client.post(VALIDATE, json={"url": url})

    assert response.status_code == 422
    error = response.json()["detail"][0]
    assert error["loc"] == ["body", "url"]
    assert "https://github.com/<owner>/<repo>/pull/<number>" in error["msg"]
    assert "input" not in error
    assert "secret" not in response.text


@pytest.mark.parametrize("body", [{}, {"url": None}, {"url": 42}])
def test_require_url_string(client: TestClient, body: dict[str, object]) -> None:
    assert client.post(VALIDATE, json=body).status_code == 422
