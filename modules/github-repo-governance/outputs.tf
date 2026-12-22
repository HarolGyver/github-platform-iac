output "html_url" {
  description = "HTTPS URL of the managed GitHub repository."
  value       = github_repository.this.html_url
}

output "ruleset_id" {
  description = "ID of the default-branch Ruleset, if enabled."
  value       = var.enable_ruleset ? github_repository_ruleset.default_branch[0].ruleset_id : null
}
