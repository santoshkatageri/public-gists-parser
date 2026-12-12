# GitHub Gists API

A lightweight HTTP API that retrieves publicly available Gists for a given GitHub user using the GitHub REST API.

## Prerequisites

- Docker
- Internet access to the GitHub REST API

No GitHub credentials or globally installed Python dependencies are required when running with Docker.

## Quick Start

Build the container image:

```bash
docker build -t gist-api:1.0.0 .
```

Run the application:

```bash
docker run --rm --name gist-api \
  -p 127.0.0.1:8080:8080 gist-api:1.0.0
```

Retrieve public Gists:

```bash
curl http://localhost:8080/octocat
```

If host port 8080 is already occupied, use `-p 127.0.0.1:8081:8080` and access the API through port 8081.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/{username}` | Retrieve a user's public Gists |
| GET | `/_health` | Application liveness check |

The Gists endpoint returns a JSON array containing public Gist objects from GitHub. An empty array is returned when the user has no public Gists.

## HTTP Status Codes

| Status | Description |
|---|---|
| 200 | Successful request |
| 400 | Invalid username |
| 404 | GitHub user not found |
| 502 | Upstream service or response failure |
| 503 | Detected GitHub API rate limiting |
| 504 | Upstream network timeout |

## Automated Tests

Run the tests in an isolated Python container:

```bash
docker run --rm \
  -v "$PWD:/workspace" \
  -w /workspace \
  python:3.12-slim \
  sh -c "pip install --no-cache-dir -r requirements-dev.txt && python -m pytest -v"
```

Alternatively, run tests in a local Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

Automated tests mock upstream GitHub responses, making them independent of network availability and GitHub rate limits.

## Architecture

The application consists of two primary modules:

- `app/main.py` — HTTP routing, username validation and error handling.
- `app/github_client.py` — GitHub API communication and public Gist filtering.

FastAPI provides the HTTP API, Uvicorn serves the application, and HTTPX handles upstream requests.

## Operability and Security

- The container runs as a dedicated non-root user.
- Upstream requests have explicit network timeouts.
- Application logs are available through standard output and standard error.
- Docker health checks use the independent liveness endpoint.
- Username validation prevents unnecessary upstream requests.
- The container listens on port 8080.

## Design Decisions and Limitations

- The original GitHub Gist objects are preserved to avoid unnecessary response transformations.
- Requests are unauthenticated by default and limited by GitHub to 60 per hour per IP. Set the optional `GITHUB_TOKEN` environment variable (a token with no scopes is enough for public gists) to raise the limit to 5,000 per hour. The token is never logged or returned.
- The current implementation retrieves the first page of Gists. Pagination is not implemented.
- Automatic retries and caching are intentionally excluded to keep the solution simple and stateless.
- Direct dependencies are version-pinned, while transitive dependencies are resolved during installation.

## Reference

[GitHub REST API — List Gists for a user](https://docs.github.com/en/rest/gists/gists#list-gists-for-a-user)

## CI and deployment

This repository holds the source, the Dockerfile and the tests. On every push to `main` (and on manual dispatch), GitHub Actions runs the tests and publishes `ghcr.io/santoshkatageri/public-gists-parser:sha-<short>`. It does not deploy anything.

Deployment is GitOps and lives in [`santoshkatageri/ship-boring-ops`](https://github.com/santoshkatageri/ship-boring-ops). Argo CD Image Updater watches GHCR for new `sha-*` tags and writes the newest one back to that repository, and Argo CD syncs the cluster from it.
