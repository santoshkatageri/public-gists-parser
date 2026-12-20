# 02-architecture.md

## System Boundaries
- **Web UI**: Vanilla HTML/JS served at `/`.
- **API**: FastAPI backend providing `{username}` and `/_health`.
- **External**: GitHub REST API.

## Topology
- Production target is **Google Cloud Run (asia-south1)**.
- Publicly accessible via HTTPS.
- Workload Identity Federation for GitHub Actions deployment.

## Data Models
- None (stateless).

## Security & Identity
- Non-root container.
- Production uses anonymous GitHub API access. No GitHub token is mounted.
- Scale-to-zero enabled.

## Production identity

The provider `projects/1004295067477/locations/global/workloadIdentityPools/gists-actions/providers/github` uses GitHub Actions OIDC. Its verified attribute condition is

```
assertion.repository_id=='1489624977' && assertion.repository_owner_id=='20514511' && assertion.ref=='refs/heads/main' && assertion.event_name=='push' && assertion.workflow_ref=='santoshkatageri/public-gists-parser/.github/workflows/deploy-cloudrun.yml@refs/heads/main' && assertion.environment=='production'
```

The deployer can write to the gists registry and act as the dedicated runtime account. A release PR changes the pinned digest. Reverting that change rolls back the release.

Terraform manages the APIs, registry, service accounts, identity federation, IAM bindings, remote state buckets and Cloud Run service. The infrastructure and application use separate state and permissions. GitHub Actions can apply the reviewed service configuration. Infrastructure changes require a separately reviewed administrator plan.
