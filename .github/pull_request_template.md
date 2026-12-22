## Resumo

- Objetivo e principais mudanças de governança/Terraform neste Pull Request.

## Arquivos / Componentes impactados

- Lista dos arquivos HCL, módulos, workflows ou documentos alterados.

## Validação

- [ ] `terraform fmt -check -recursive && terraform validate` passou localmente
- [ ] `tflint --recursive && trivy config --severity HIGH,CRITICAL .` sem achados HIGH/CRITICAL
- [ ] Nenhum segredo, `*.tfstate*`, `*.tfvars` real ou `.context/` incluído no stage
