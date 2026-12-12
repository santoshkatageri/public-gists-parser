from unittest.mock import patch

import httpx

from app.github_client import get_public_gists


def test_get_public_gists(monkeypatch):

    monkeypatch.delenv("GITHUB_TOKEN", raising=False)

    mock_gists = [
        {
            "id": "gist-1",
            "description": "Hello world!",
            "public": True,
        },
        {
            "id": "gist-2",
            "description": "Private Gist",
            "public": False,
        },
    ]

    url = "https://api.github.com/users/octocat/gists"

    mock_response = httpx.Response(
        status_code=200,
        json=mock_gists,
        request=httpx.Request("GET", url),
    )

    with patch(
        "app.github_client.httpx.get",
        return_value=mock_response,
    ) as mock_get:

        result = get_public_gists("octocat")

        mock_get.assert_called_once_with(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
            },
            timeout=10,
        )

    assert result == [mock_gists[0]]

def test_get_public_gists_empty():

    mock_response = httpx.Response(
        status_code=200,
        json=[],
        request=httpx.Request(
            "GET",
            "https://api.github.com/users/octocat/gists",
        ),
    )

    with patch(
        "app.github_client.httpx.get",
        return_value=mock_response,
    ):
        result = get_public_gists("octocat")

    assert result == []


def _ok_response():
    return httpx.Response(
        status_code=200,
        json=[],
        request=httpx.Request(
            "GET", "https://api.github.com/users/octocat/gists"
        ),
    )


def test_token_is_sent_when_configured(monkeypatch):

    monkeypatch.setenv("GITHUB_TOKEN", "  test-token  ")

    with patch(
        "app.github_client.httpx.get",
        return_value=_ok_response(),
    ) as mock_get:
        get_public_gists("octocat")

    headers = mock_get.call_args.kwargs["headers"]
    assert headers["Authorization"] == "Bearer test-token"


def test_no_authorization_header_without_token(monkeypatch):

    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setenv("GITHUB_TOKEN", "   ")

    with patch(
        "app.github_client.httpx.get",
        return_value=_ok_response(),
    ) as mock_get:
        get_public_gists("octocat")

    assert "Authorization" not in mock_get.call_args.kwargs["headers"]
