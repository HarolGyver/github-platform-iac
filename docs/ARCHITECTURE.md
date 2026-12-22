# Arquitetura — `github-platform-iac`

## Visão Geral e Fluxo Principal

Este repositório centraliza a governança de repositórios GitHub da conta `HarolGyver` como código declarativo (**Governance as Code**). O arquivo raiz `main.tf` itera sobre `var.repositories` (`for_each`) e aciona o módulo `modules/github-repo-governance/` para aplicar configurações de merge (`squash-only`, `delete_branch_on_merge`), visibilidade, segurança básica e `github_repository_ruleset` na branch padrão (`~DEFAULT_BRANCH`).

## Fronteiras e Regras de Dependência

| Camada / Caminho | Responsabilidade Única | Depende De |
| :--- | :--- | :--- |
| `main.tf`, `variables.tf`, `outputs.tf` | Declaração da frota de repositórios e saídas agregadas | `modules/github-repo-governance/` |
| `modules/github-repo-governance/` | Encapsular `github_repository` (com `prevent_destroy`) e `github_repository_ruleset` | Provider `integrations/github` |
| `imports.tf.example` | Modelo declarativo (`import {}`) para adotar repos/rulesets existentes sem recriá-los | IDs reais da API do GitHub |
| `.github/workflows/terraform.yml` | CI/CD DevSecOps: `fmt`, `validate`, `tflint`, `trivy` e `plan` em PRs; `apply` controlado na `main` | Actions pinadas por SHA |

## Autenticação e Variáveis Exigidas (Somente Nomes)

- **GitHub Provider:** autenticado via variável de ambiente `GITHUB_TOKEN` (Fine-grained PAT com escopo mínimo `Administration: Read & Write`, `Metadata: Read`, ou GitHub App installation token).
- **State remoto (produção):** configure `backend "s3"` (com `encrypt = true` e `use_lockfile = true`) ou HCP Terraform fora do Git antes de rodar `apply` em CI.

## Restrições Operacionais e DevSecOps

- `prevent_destroy = true` protege repositórios contra remoção acidental em caso de erro no `tfvars`.
- Status checks obrigatórios usam `integration_id = 15368` (GitHub Actions oficial) para impedir *spoofing* por apps de terceiros.
- Repositórios privados em conta pessoal GitHub Free não suportam Rulesets (`HTTP 403`), por isso o módulo expõe `enable_ruleset = bool`.
