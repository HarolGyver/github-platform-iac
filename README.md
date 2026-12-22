# **Português (BR)** | [English](./README.en.md)

## github-platform-iac

**Governance as Code** para gerenciar repositórios GitHub, Rulesets de proteção da branch padrão e padrões DevSecOps de forma declarativa com **Terraform**.

> **Status:** Em desenvolvimento inicial na branch local `develop` (ainda não publicado na `main`).

## Arquitetura

- `modules/github-repo-governance/` — Módulo reutilizável que gerencia `github_repository` (com `prevent_destroy = true`, `squash-only`, `delete_branch_on_merge`) e `github_repository_ruleset` na `~DEFAULT_BRANCH` (`deletion`, `non_fast_forward`, `required_linear_history`, `pull_request` e `required_status_checks` com `integration_id = 15368`).
- `main.tf` / `variables.tf` / `outputs.tf` — Itera sobre `var.repositories` (`for_each`) declarando toda a frota de repositórios.
- `terraform.tfvars.example` — Catálogo de exemplo contendo os repositórios atuais de `HarolGyver`.
- `imports.tf.example` — Blocos declarativos `import {}` para adotar repositórios e Rulesets existentes **sem apagá-los nem recriá-los**.
- `.github/workflows/terraform.yml` — Pipeline DevSecOps (`fmt`, `validate`, `tflint`, `trivy config` e `plan` em PRs; `apply` manual/protegido apenas na `main`).

## Como Validar Localmente (Sem Credenciais)

```bash
terraform init -backend=false
terraform fmt -check -recursive
terraform validate
```

## Como Adotar Repositórios Existentes (Importação Segura)

1. Copie `terraform.tfvars.example` para `terraform.tfvars` (gitignorado) e ajuste os campos conforme necessário.
2. Copie `imports.tf.example` para `imports.tf` com os IDs reais dos Rulesets.
3. Exporte `GITHUB_TOKEN` (Fine-grained PAT com `Administration: Read & Write` e `Metadata: Read`) e execute:

```bash
terraform init
terraform plan
```

Confirme no `plan` que os recursos aparecem como `import` / `no changes` antes de rodar `terraform apply`.

## Contexto Multi-IA

Este repositório foi inicializado com a skill `multi-ai-context-kit` (`AGENTS.md` enxuto, `docs/ARCHITECTURE.md` e `.context/` local fora do Git).
