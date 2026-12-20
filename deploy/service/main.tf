variable "digest" {
  type = string
  validation {
    condition     = can(regex("^sha256:[0-9a-f]{64}$", var.digest))
    error_message = "Use the immutable SHA-256 digest of the reviewed GHCR release."
  }
}

resource "google_cloud_run_v2_service" "parser" {
  name                 = "public-gists-parser"
  location             = "asia-south1"
  ingress              = "INGRESS_TRAFFIC_ALL"
  invoker_iam_disabled = true
  deletion_protection  = true
  template {
    service_account = "gists-runtime@havcon.iam.gserviceaccount.com"
    timeout         = "30s"
    scaling {
      min_instance_count = 0
      max_instance_count = 3
    }
    containers {
      image = "asia-south1-docker.pkg.dev/havcon/gists/public-gists-parser@${var.digest}"
      ports { container_port = 8080 }
      resources {
        limits   = { cpu = "1", memory = "512Mi" }
        cpu_idle = true
      }
      startup_probe {
        http_get {
          path = "/_health"
          port = 8080
        }
        period_seconds    = 5
        failure_threshold = 12
      }
    }
  }
  traffic {
    type    = "TRAFFIC_TARGET_ALLOCATION_TYPE_LATEST"
    percent = 100
  }
}

output "url" { value = google_cloud_run_v2_service.parser.uri }
