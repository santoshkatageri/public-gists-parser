# 03-program-design.md

## Module Layout
- `app/main.py`: Route handlers.
- `app/github_client.py`: Upstream API calls.
- `app/templates/`: HTML/JS for UI (or embedded in `main.py`).

## Core Types
- `Gist`: id, description, public, files (map).
- `GistFile`: filename, type, language, raw_url.

## Service Interfaces
- `get_public_gists(username: str) -> List[dict]`

## Test Seams
- `unittest.mock` for `httpx` calls in tests.
- Playwright for visual verification of UI.
