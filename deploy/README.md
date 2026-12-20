# Terraform deployment

The production project is `havcon` in `asia-south1`. Both roots use Terraform 1.16.4 and versioned GCS state. Use Application Default Credentials locally. Never commit state, saved plans or credentials.

## Infrastructure

Administrators own `infra`. Existing resources were adopted through the import blocks. The two private state buckets were bootstrapped once using local Terraform state, then infrastructure state was migrated to GCS. Use the existing backend for all subsequent runs.

Run the following from this directory for a reviewed infrastructure change.

```sh
terraform -chdir=infra init -lockfile=readonly
terraform -chdir=infra plan -out=infra.tfplan
terraform -chdir=infra show infra.tfplan
```

After review, the authorized operator applies that exact plan using `terraform -chdir=infra apply infra.tfplan`. Keep infrastructure permissions separate from the release identity.

## Production releases

Review the source commit, successful image build and GHCR digest. Change `service/release.auto.tfvars.json` in a PR. The main branch workflow mirrors the selected artifact, verifies the digest, plans the service, applies the saved plan and checks `/_health`. It has access only to the service state bucket. The API is public and uses anonymous GitHub requests.

To roll back, restore the previous digest in a new PR. Deleting the workflow does not remove the service. A failed readiness check requires investigation before another release.

An administrator bootstrapped the initial public service using a reviewed Terraform plan. The release account can read and update only the existing parser service. It cannot create services or change their IAM policies. The separate read-only operation role lets Terraform monitor updates. If the service must be recreated, an administrator must review the bootstrap plan and restore the service binding afterward.
