variable "name" {
  description = "Repository name."
  type        = string
}

variable "description" {
  description = "Repository description."
  type        = string
  default     = ""
}

variable "visibility" {
  description = "Repository visibility (public or private)."
  type        = string
  default     = "public"

  validation {
    condition     = contains(["public", "private"], var.visibility)
    error_message = "visibility must be either 'public' or 'private'."
  }
}

variable "has_issues" {
  description = "Enable GitHub Issues."
  type        = bool
  default     = true
}

variable "has_wiki" {
  description = "Enable GitHub Wiki."
  type        = bool
  default     = false
}

variable "has_projects" {
  description = "Enable GitHub Projects."
  type        = bool
  default     = false
}

variable "vulnerability_alerts" {
  description = "Enable Dependabot vulnerability alerts."
  type        = bool
  default     = true
}

variable "topics" {
  description = "Repository discovery topics."
  type        = list(string)
  default     = []
}

variable "allow_squash_merge" {
  description = "Allow squash merges on pull requests."
  type        = bool
  default     = true
}

variable "allow_merge_commit" {
  description = "Allow merge commits on pull requests."
  type        = bool
  default     = false
}

variable "allow_rebase_merge" {
  description = "Allow rebase merges on pull requests."
  type        = bool
  default     = false
}

variable "delete_branch_on_merge" {
  description = "Automatically delete head branches after merging pull requests."
  type        = bool
  default     = true
}

variable "enable_ruleset" {
  description = "Enable default-branch Ruleset (requires public repo or GitHub Pro for private repos)."
  type        = bool
  default     = true
}

variable "ruleset_name" {
  description = "Display name for the default-branch Ruleset."
  type        = string
  default     = "Protect default branch"
}

variable "required_approving_review_count" {
  description = "Minimum approving reviews before merge (use 0 for solo maintainers, 1+ for teams)."
  type        = number
  default     = 0
}

variable "dismiss_stale_reviews_on_push" {
  description = "Dismiss approved reviews when new commits are pushed."
  type        = bool
  default     = true
}

variable "require_conversation_resolution" {
  description = "Require all review conversations to be resolved before merge."
  type        = bool
  default     = true
}

variable "require_linear_history" {
  description = "Require linear commit history on the default branch."
  type        = bool
  default     = true
}

variable "required_status_checks" {
  description = "List of status check context names required before merge."
  type        = list(string)
  default     = []
}

variable "github_actions_integration_id" {
  description = "Official GitHub App integration ID allowed to report required status checks (15368 = GitHub Actions)."
  type        = number
  default     = 15368
}

variable "strict_required_status_checks" {
  description = "Require branches to be up to date before merging."
  type        = bool
  default     = true
}
