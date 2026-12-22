# Política de Segurança / Security Policy

## Reportando Vulnerabilidades / Reporting a Vulnerability

Não abra issues públicas para tokens, credenciais ou configurações sensíveis expostas. Utilize **Security → Advisories → Report a vulnerability** no GitHub.

## Controles DevSecOps Aplicados

- Autenticação do provider `integrations/github` exclusivamente via variável de ambiente (`GITHUB_TOKEN` Fine-grained PAT de mínimo privilégio ou GitHub App).
- `prevent_destroy = true` em `github_repository` para impedir deleção acidental.
- Rulesets travando `deletion`, `non_fast_forward`, histórico linear e `integration_id = 15368` nos status checks obrigatórios.
- GitHub Actions pinadas por commit SHA completo de 40 caracteres com `permissions: contents: read`.
- `.gitignore` bloqueando `.context/`, `.env*`, chaves privadas, `*.tfstate*` e `*.tfvars`.
