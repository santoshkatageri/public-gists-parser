from unittest.mock import patch

import httpx

from app.github_client import get_public_gists


def test_get_public_gists():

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
