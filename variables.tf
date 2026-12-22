variable "github_owner" {
  description = "GitHub user or organization owning the managed repositories."
  type        = string
}

variable "repositories" {
  description = "Map of GitHub repositories managed by Governance as Code."
  type = map(object({
    description                     = optional(string, "")
    visibility                      = optional(string, "public")
    has_issues                      = optional(bool, true)
    has_wiki                        = optional(bool, false)
    has_projects                    = optional(bool, false)
    vulnerability_alerts            = optional(bool, true)
    enable_ruleset                  = optional(bool, true)
    required_approving_review_count = optional(number, 0)
    required_status_checks          = optional(list(string), [])
    github_actions_integration_id   = optional(number, 15368)
    strict_required_status_checks   = optional(bool, true)
    require_conversation_resolution = optional(bool, true)
    require_linear_history          = optional(bool, true)
    dismiss_stale_reviews_on_push   = optional(bool, true)
    topics                          = optional(list(string), [])
    delete_branch_on_merge          = optional(bool, true)
    allow_squash_merge              = optional(bool, true)
    allow_merge_commit              = optional(bool, false)
    allow_rebase_merge              = optional(bool, false)
  }))
  default = {}
}
