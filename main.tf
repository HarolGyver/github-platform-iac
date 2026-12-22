module "repository" {
  source   = "./modules/github-repo-governance"
  for_each = var.repositories

  name                            = each.key
  description                     = each.value.description
  visibility                      = each.value.visibility
  has_issues                      = each.value.has_issues
  has_wiki                        = each.value.has_wiki
  has_projects                    = each.value.has_projects
  vulnerability_alerts            = each.value.vulnerability_alerts
  topics                          = each.value.topics
  enable_ruleset                  = each.value.enable_ruleset
  required_approving_review_count = each.value.required_approving_review_count
  required_status_checks          = each.value.required_status_checks
  github_actions_integration_id   = each.value.github_actions_integration_id
  strict_required_status_checks   = each.value.strict_required_status_checks
  require_conversation_resolution = each.value.require_conversation_resolution
  require_linear_history          = each.value.require_linear_history
  dismiss_stale_reviews_on_push   = each.value.dismiss_stale_reviews_on_push
  delete_branch_on_merge          = each.value.delete_branch_on_merge
  allow_squash_merge              = each.value.allow_squash_merge
  allow_merge_commit              = each.value.allow_merge_commit
  allow_rebase_merge              = each.value.allow_rebase_merge
}
