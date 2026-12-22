provider "github" {
  owner = var.github_owner
  # Authentication is provided strictly via environment variables (GITHUB_TOKEN or GitHub App).
}
