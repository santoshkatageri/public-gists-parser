import os

import httpx

GITHUB_API_URL = "https://api.github.com"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

REQUEST_TIMEOUT = 10  # seconds

def _headers() -> dict[str, str]:
    # Optional token: raises GitHub's limit from 60 to 5,000 requests per hour.
    # Read per call so a rotated Secret takes effect without code changes.
    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if token:
        return {**HEADERS, "Authorization": f"Bearer {token}"}
    return HEADERS


def get_public_gists(username: str) -> list[dict]:

    url = f"{GITHUB_API_URL}/users/{username}/gists"

    response = httpx.get(url, headers=_headers(), timeout=REQUEST_TIMEOUT)

    response.raise_for_status()

    gists = response.json()

    return [
       gist
       for gist in gists
       if gist.get("public") is True
    ]