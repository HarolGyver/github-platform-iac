output "repositories" {
  description = "Managed GitHub repositories with URL and Ruleset ID."
  value = {
    for name, repo in module.repository : name => {
      html_url   = repo.html_url
      ruleset_id = repo.ruleset_id
    }
  }
}
