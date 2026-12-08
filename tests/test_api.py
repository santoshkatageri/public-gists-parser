
"""Tests for the FastAPI HTTP endpoints."""

from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from app.main import app

# TestClient executes HTTP requests against the application
# without starting a separate Uvicorn server.
client = TestClient(app)


def test_health_check():
    """Verify that the application is healthy."""

    response = client.get("/_health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_list_gists():
    """Verify that the API returns a user's public Gists."""

    mock_gists = [
        {
            "id": "gist-1",
            "description": "Hello world!",
            "public": True,
        }
    ]

    with patch(
        "app.main.get_public_gists",
        return_value=mock_gists,
    ) as mock_get:

        response = client.get("/octocat")

        mock_get.assert_called_once_with("octocat")

    assert response.status_code == 200
    assert response.json() == mock_gists


def test_empty_gists():
    """Verify that users without Gists receive an empty list."""

    with patch(
        "app.main.get_public_gists",
        return_value=[],
    ):
        response = client.get("/octocat")

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_username():
    """Reject invalid usernames without contacting GitHub."""

    with patch("app.main.get_public_gists") as mock_get:

        response = client.get("/invalid_user")

        mock_get.assert_not_called()

    assert response.status_code == 400
    assert response.json() == {
        "detail": "Invalid GitHub username"
    }


def test_user_not_found():
    """Translate GitHub's 404 response into an API 404."""

    request = httpx.Request(
        "GET",
        "https://api.github.com/users/unknown-user/gists",
    )

    upstream_response = httpx.Response(
        status_code=404,
        request=request,
    )

    error = httpx.HTTPStatusError(
        "User not found",
        request=request,
        response=upstream_response,
    )

    with patch(
        "app.main.get_public_gists",
        side_effect=error,
    ):
        response = client.get("/unknown-user")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "GitHub user not found"
    }


def test_github_timeout():
    """Translate an upstream timeout into HTTP 504."""

    with patch(
        "app.main.get_public_gists",
        side_effect=httpx.ReadTimeout("Request timed out"),
    ):
        response = client.get("/octocat")

    assert response.status_code == 504


def test_github_connection_error():
    """Translate a network failure into HTTP 502."""

    with patch(
        "app.main.get_public_gists",
        side_effect=httpx.ConnectError("Connection failed"),
    ):
        response = client.get("/octocat")

    assert response.status_code == 502


def test_github_rate_limit():
    """Translate GitHub rate limiting into HTTP 503."""

    request = httpx.Request(
        "GET",
        "https://api.github.com/users/octocat/gists",
    )

    upstream_response = httpx.Response(
        status_code=403,
        headers={"X-RateLimit-Remaining": "0"},
        request=request,
    )

    error = httpx.HTTPStatusError(
        "Rate limit exceeded",
        request=request,
        response=upstream_response,
    )

    with patch(
        "app.main.get_public_gists",
        side_effect=error,
    ):
        response = client.get("/octocat")

    assert response.status_code == 503


def test_invalid_upstream_response():
    """Handle malformed GitHub response data."""

    with patch(
        "app.main.get_public_gists",
        side_effect=ValueError("Invalid JSON"),
    ):
        response = client.get("/octocat")

    assert response.status_code == 502
