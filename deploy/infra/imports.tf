import {
  for_each = local.apis
  to       = google_project_service.api[each.key]
  id       = "havcon/${each.key}.googleapis.com"
}
import {
  for_each = toset(["gists-runtime", "gists-deploy"])
  to       = google_service_account.account[each.key]
  id       = "projects/havcon/serviceAccounts/${each.key}@havcon.iam.gserviceaccount.com"
}
import {
  to = google_artifact_registry_repository.gists
  id = "projects/havcon/locations/asia-south1/repositories/gists"
}
import {
  to = google_iam_workload_identity_pool.actions
  id = "projects/havcon/locations/global/workloadIdentityPools/gists-actions"
}
import {
  to = google_iam_workload_identity_pool_provider.github
  id = "projects/havcon/locations/global/workloadIdentityPools/gists-actions/providers/github"
}
import {
  to = google_service_account_iam_member.github
  id = "projects/havcon/serviceAccounts/gists-deploy@havcon.iam.gserviceaccount.com roles/iam.workloadIdentityUser ${local.principal}"
}
import {
  to = google_service_account_iam_member.runtime
  id = "projects/havcon/serviceAccounts/gists-runtime@havcon.iam.gserviceaccount.com roles/iam.serviceAccountUser ${local.deployer}"
}
import {
  to = google_artifact_registry_repository_iam_member.writer
  id = "projects/havcon/locations/asia-south1/repositories/gists roles/artifactregistry.writer ${local.deployer}"
}
import {
  to = google_project_iam_custom_role.release
  id = "projects/havcon/roles/gistsParserRelease"
}
import {
  to = google_project_iam_member.release
  id = "havcon projects/havcon/roles/gistsParserRelease ${local.deployer} ParserServiceOnly"
}
