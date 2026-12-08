import httpx

GITHUB_API_URL = "https://api.github.com"

HEADERS = {
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

REQUEST_TIMEOUT = 10  # seconds

def get_public_gists(username: str) -> list[dict]:

    url = f"{GITHUB_API_URL}/users/{username}/gists"

    response = httpx.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)

    response.raise_for_status()

    gists = response.json()

    return [
       gist
       for gist in gists
       if gist.get("public") is True
    ]