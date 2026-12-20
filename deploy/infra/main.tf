locals {
  apis      = toset(["run", "artifactregistry", "iam", "iamcredentials", "sts"])
  deployer  = "serviceAccount:gists-deploy@havcon.iam.gserviceaccount.com"
  principal = "principalSet://iam.googleapis.com/projects/1004295067477/locations/global/workloadIdentityPools/gists-actions/attribute.repository_id/1489624977"
}
resource "google_project_service" "api" {
  for_each           = local.apis
  service            = "${each.key}.googleapis.com"
  disable_on_destroy = false
}
resource "google_artifact_registry_repository" "gists" {
  location      = "asia-south1"
  repository_id = "gists"
  format        = "DOCKER"
  lifecycle { prevent_destroy = true }
}
resource "google_service_account" "account" {
  for_each   = toset(["gists-runtime", "gists-deploy"])
  account_id = each.key
}
resource "google_iam_workload_identity_pool" "actions" {
  workload_identity_pool_id = "gists-actions"
}
resource "google_iam_workload_identity_pool_provider" "github" {
  workload_identity_pool_id          = google_iam_workload_identity_pool.actions.workload_identity_pool_id
  workload_identity_pool_provider_id = "github"
  attribute_mapping = {
    "google.subject"          = "assertion.sub"
    "attribute.repository_id" = "assertion.repository_id"
  }
  attribute_condition = "assertion.repository_id=='1489624977' && assertion.repository_owner_id=='20514511' && assertion.ref=='refs/heads/main' && assertion.event_name=='push' && assertion.workflow_ref=='santoshkatageri/public-gists-parser/.github/workflows/deploy-cloudrun.yml@refs/heads/main' && assertion.environment=='production'"
  oidc { issuer_uri = "https://token.actions.githubusercontent.com" }
}
resource "google_service_account_iam_member" "github" {
  service_account_id = google_service_account.account["gists-deploy"].name
  role               = "roles/iam.workloadIdentityUser"
  member             = local.principal
}
resource "google_service_account_iam_member" "runtime" {
  service_account_id = google_service_account.account["gists-runtime"].name
  role               = "roles/iam.serviceAccountUser"
  member             = local.deployer
}
resource "google_artifact_registry_repository_iam_member" "writer" {
  location   = "asia-south1"
  repository = google_artifact_registry_repository.gists.repository_id
  role       = "roles/artifactregistry.writer"
  member     = local.deployer
}
resource "google_project_iam_custom_role" "release" {
  role_id     = "gistsParserRelease"
  title       = "Parser service release"
  permissions = ["run.services.create", "run.services.get", "run.services.update", "run.services.setIamPolicy"]
}
resource "google_project_iam_member" "release" {
  project = "havcon"
  role    = google_project_iam_custom_role.release.name
  member  = local.deployer
  condition {
    title      = "ParserServiceOnly"
    expression = "resource.name.endsWith('/locations/asia-south1/services/public-gists-parser')"
  }
}

resource "google_storage_bucket" "state" {
  for_each                    = toset(["infra", "service"])
  name                        = "havcon-1004295067477-gists-${each.key}-tfstate"
  location                    = "ASIA-SOUTH1"
  uniform_bucket_level_access = true
  public_access_prevention    = "enforced"
  versioning { enabled = true }
  lifecycle_rule {
    action { type = "Delete" }
    condition { num_newer_versions = 20 }
  }
  lifecycle { prevent_destroy = true }
}
resource "google_storage_bucket_iam_member" "service_state" {
  bucket = google_storage_bucket.state["service"].name
  role   = "roles/storage.objectAdmin"
  member = local.deployer
}

# Operations have their own resource names, separate from the service.
resource "google_project_iam_custom_role" "poll" {
  role_id     = "gistsOperationReader"
  title       = "Read Cloud Run release operations"
  permissions = ["run.operations.get"]
}
resource "google_project_iam_member" "poll" {
  project = "havcon"
  role    = google_project_iam_custom_role.poll.name
  member  = local.deployer
}
