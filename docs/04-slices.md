# 04-slices.md

### slice-1-gists-ui: Clean HTML/JS Gist Explorer UI
- owned_paths:
  - app/main.py
  - app/templates/
  - tests/test_ui.py
- depends_on: []
- status: queued
- goal: Add `GET /` serving interactive UI to search gists. Preserves `GET /{username}` and `GET /_health`. Verified with Playwright.

### slice-2-cloudrun-gitops: Declarative Cloud Run Deployment
- owned_paths:
  - deploy/cloudrun-service.yaml
  - .github/workflows/deploy-cloudrun.yml
- depends_on: [slice-1-gists-ui]
- status: queued
- goal: Deploy to Google Cloud Run (asia-south1) using GitOps. Pinned SHAs. Scale-to-zero enabled.
