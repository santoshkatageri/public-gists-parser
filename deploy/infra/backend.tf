terraform {
  backend "gcs" {
    bucket = "havcon-1004295067477-gists-infra-tfstate"
    prefix = "production"
  }
}
