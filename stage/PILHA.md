# Stage: propostas esperando o CEO

Atualizado em 2026-12-04T16:28:54.182226+00:00. 1 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-001 · OWASP Benchmark: subir cmdi (hoje 0,06) tratando exec com argumentos de ambiente e ProcessBuilder.command(...), sem olhar os casos de validação

- Área: regras-precisao · agente: trabalhador-regras-precisao · onda 1 · versão 18edb0aecc37
- Entrou no stage: 2026-12-04T16:12:20.151905+00:00
- Arquivos (3): `audit-rules/packs/core-security/remediation/remediation.yml`, `audit-rules/packs/core-security/rules/sentinel-injection.yml`, `audit-rules/packs/core-security/tests/sentinel-injection.java`
- Testes que passaram: 3/3
- Depois: recall de validação 85.7, falso positivo 41.4, duplicação 0.0
- Sem número: recall_validacao_antes, falso_positivo_antes
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Detalhes: `propostas/L-001/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-001` ou `python -m enxame rejeitar L-001 --motivo "..."`
