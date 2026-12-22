# **English** | [Português (BR)](./README.md)

## github-platform-iac

**Governance as Code** to manage GitHub repositories, default-branch Rulesets, and DevSecOps standards declaratively with **Terraform**.

> **Status:** Initial development on the local `develop` branch (not yet pushed to `main`).

## Architecture

- `modules/github-repo-governance/` — Reusable module managing `github_repository` (`prevent_destroy = true`, `squash-only`, `delete_branch_on_merge`) and `github_repository_ruleset` targeting `~DEFAULT_BRANCH` (`deletion`, `non_fast_forward`, `required_linear_history`, `pull_request`, and `required_status_checks` locked to `integration_id = 15368`).
- `main.tf` / `variables.tf` / `outputs.tf` — Iterates over `var.repositories` (`for_each`) to govern the entire repository fleet.
- `terraform.tfvars.example` — Sample fleet catalog matching the current `HarolGyver` repositories.
- `imports.tf.example` — Declarative `import {}` blocks to adopt existing repositories and Rulesets **without destroying or recreating them**.
- `.github/workflows/terraform.yml` — DevSecOps pipeline (`fmt`, `validate`, `tflint`, `trivy config`, and `plan` on PRs; gated `apply` only on `main`).

## Local Validation (No Credentials Required)

```bash
terraform init -backend=false
terraform fmt -check -recursive
terraform validate
```

## Adopting Existing Repositories (Safe Import)

1. Copy `terraform.tfvars.example` to `terraform.tfvars` (gitignored) and adjust repository attributes as needed.
2. Copy `imports.tf.example` to `imports.tf` with the live Ruleset IDs.
3. Export `GITHUB_TOKEN` (fine-grained PAT with `Administration: Read & Write` and `Metadata: Read`) and run:

```bash
terraform init
terraform plan
```

Verify the plan reports `import` / `no changes` before running `terraform apply`.

## Multi-AI Context

Bootstrapped with the `multi-ai-context-kit` skill (lean `AGENTS.md`, `docs/ARCHITECTURE.md`, and gitignored local `.context/`).
