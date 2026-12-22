# AGENTS.md

## Contexto do Projeto

Governance as Code para gerenciar repositórios GitHub, Rulesets e padrões DevSecOps de forma declarativa com Terraform.
Stack: Terraform (>= 1.16, < 2.0), `integrations/github` (`~> 6.13`), `tflint`, `trivy` e GitHub Actions.

## Invariantes Inegociáveis

- **Idioma:** responda e documente em PT-BR; mantenha HCL, variáveis, nomes de recursos e commits (Conventional Commits) em inglês.
- **Zero segredos e minimização de dados:** autentique o provider via env (`GITHUB_TOKEN` ou GitHub App); nunca versione tokens, `*.tfstate*`, `*.tfvars`, `imports.tf` gerados com dados reais, IDs de recursos ou nomes de repositórios privados (mantenha apenas `*.example` fictícios/sanitizados).
- **Providers e Actions pinados:** mantenha `versions.tf` com constraints pessimistas (`~> X.Y`), `.terraform.lock.hcl` versionado e GitHub Actions pinadas por commit SHA completo de 40 caracteres (`@<sha> # vX.Y.Z`).
- **Segurança de Rulesets:** proteja `~DEFAULT_BRANCH` bloqueando `deletion` e `non_fast_forward`, exigindo PR, histórico linear e `integration_id = 15368` (GitHub Actions oficial) em `required_status_checks`.
- **Anti-destruição:** configure `prevent_destroy = true` em recursos críticos de repositório para impedir exclusão acidental via `terraform apply`.
- **Workflow de branches:** desenvolva na branch local `develop` (ou branches `feat/`/`fix/`) e nunca faça push direto na `main` sem revisão e aprovação.

## Fronteiras Arquiteturais

- Toda lógica reutilizável de governança vive em `modules/github-repo-governance/`.
- A raiz (`main.tf`, `variables.tf`, `outputs.tf`) apenas instancia o módulo via `for_each = var.repositories`.
- Nunca adicione `required_status_checks` com nomes de jobs inexistentes em um repositório alvo (evita travamento de PRs).

## Autonomia Graduada por Risco

- **Executar direto (com Quality Gate):** ajustes em HCL, variáveis, documentação, `terraform fmt`, `validate`, `tflint` e `trivy config`.
- **Alinhar antes com o humano:** remoção de repositórios do mapa `var.repositories`, `terraform apply` real contra a conta GitHub, mudança de visibilidade ou push para `main`.

## Quality Gate e Comandos Exatos

Execute antes de qualquer commit ou Pull Request:

1. Formatação e validação Terraform:
   `terraform fmt -check -recursive && terraform validate`
2. Lint e segurança IaC (quando instalados localmente):
   `tflint --recursive && trivy config --severity HIGH,CRITICAL .`
3. Higiene de segredos:
   `gitleaks git --pre-commit --staged`

## Divulgação Progressiva (Gatilhos de Leitura)

- **Início ou retomada de sessão:** leia `.context/STATE.md` e `.context/PLAN.md` (se existirem) + `git status -sb`.
- **Mudança de módulo, autenticação ou estratégia de state/import:** abra `docs/ARCHITECTURE.md`.
- **Decisões irreversíveis ou armadilhas do provider GitHub:** consulte `docs/DECISIONS.md` (criar sob demanda).
- **Ao concluir cada solicitação ou trocar de IA:** atualize `.context/STATE.md` (< 60 linhas, sem segredos/caminhos locais) e `.context/PLAN.md`, versionando ambos no Git para subir no `git push`.
