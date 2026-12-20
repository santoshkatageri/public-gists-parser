# 04-slices.md

### slice-1-gists-ui: Clean HTML/JS Gist Explorer UI
- owned_paths: app/main.py, app/templates/, tests/test_ui.py
- status: queued
- goal: Add `GET /` serving interactive UI to search gists. Preserves `GET /{username}` and `GET /_health`. Verified with Playwright.

### slice-2-cloudrun-gitops: Declarative Cloud Run Deployment
- status: blocked
- owned_paths: deploy/cloudrun-service.yaml, .github/workflows/deploy-cloudrun.yml
- goal: Deploy to Google Cloud Run (asia-south1) using GitOps. Pinned SHAs. Scale-to-zero enabled.
The overnight queue is blocked for this slice because the manual release worktree already owns these paths. Mark it done after the production health check passes.
