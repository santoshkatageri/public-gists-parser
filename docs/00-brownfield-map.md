# 00-brownfield-map.md

## Entrypoints
- `app/main.py`: FastAPI application.
- `app/github_client.py`: GitHub API client.
- `Dockerfile`: Non-root container (UID 10001), port 8080.
- `.github/workflows/ci-ghcr.yml`: Test and Publish to GHCR.

## Endpoints
- `GET /{username}`: Returns public gists for a user.
- `GET /_health`: Health check endpoint.

## Commands
- Run: `uvicorn app.main:app --host 0.0.0.0 --port 8080`
- Test: `PYTHONPATH=. pytest`
- Lint: `TODO`
- Typecheck: `TODO`

## Global State & Risks
- `os.environ.get("GITHUB_TOKEN")` is optional. Production uses anonymous requests and shares the upstream rate limit.
- Synchronous `httpx.get` calls in `github_client.py` (blocking).

## Strangler Seams
- `app/main.py` is the entry point for all HTTP routes.
- `app/github_client.py` handles external API logic.
