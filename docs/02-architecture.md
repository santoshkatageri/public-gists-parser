# 02-architecture.md

## System Boundaries
- **Web UI**: Vanilla HTML/JS served at `/`.
- **API**: FastAPI backend providing `{username}` and `/_health`.
- **External**: GitHub REST API.

## Topology
- Deployed on **Google Cloud Run (asia-south1)**.
- Publicly accessible via HTTPS.
- Workload Identity Federation for GitHub Actions deployment.

## Data Models
- None (stateless).

## Security & Identity
- Non-root container.
- Secret management via Cloud Run for `GITHUB_TOKEN`.
- Scale-to-zero enabled.
