# Contribuindo / Contributing

## Fluxo de Trabalho / Workflow

1. Desenvolva sempre em uma branch dedicada (`develop`, `feat/`, `fix/`, `docs/`, `chore/`).
2. Antes de abrir Pull Request, execute localmente:

```bash
terraform fmt -check -recursive
terraform validate
tflint --recursive
trivy config --severity HIGH,CRITICAL .
gitleaks git --pre-commit --staged
```

3. Nunca faça commit de `*.tfstate*`, `*.tfvars` reais (use apenas `terraform.tfvars.example`), tokens ou arquivos de `.context/`.
4. Abra o Pull Request usando `.github/pull_request_template.md` e confirme os checks do GitHub Actions verdes.
