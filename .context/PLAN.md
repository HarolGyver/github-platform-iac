# Plano Tático da Branch (`develop`)

## Próximos Passos
- [ ] Rodar `GITHUB_TOKEN="$(gh auth token)" terraform plan` localmente e confirmar imports (`0 to destroy`)
- [ ] Promover `develop` → `main` via Pull Request e ativar `enable_ruleset = true` no próprio `github-platform-iac`
- [ ] Configurar backend remoto criptografado (S3 com `use_lockfile = true` ou HCP Terraform) antes de automatizar `apply` na CI

## Concluídos
- [x] Verificar versões estáveis e SHAs ao vivo (`gh api` + Context7 MCP)
- [x] Criar módulo Terraform, governança pública e pipeline `.github/workflows/terraform.yml`
- [x] Criar `scripts/generate_imports.py` e migrar `vulnerability_alerts` para recurso dedicado
- [x] Versionar `.context/` no Git e adotar atualização a cada solicitação
- [x] Auditar segurança, sanitizar `*.example`, adicionar `imports.tf` ao `.gitignore` e expurgar histórico antigo de `origin/develop`
