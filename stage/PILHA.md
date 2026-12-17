# Stage: propostas esperando o CEO

Atualizado em 2026-12-17T08:01:58.299746+00:00. 1 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-078 · Lista permitida com throw/return é ignorada em SQL, LDAP, XPath e cmdi: 'if (!Set.of("a","b").contains(o)) throw' e 'if (!o.matches("[a-z]+")) return' ainda acusam; o sanitizador by-side-effect existe em sentinel-taint.yml:157-171 e falta em sentinel-injection.yml (e na regra sentinel-sql-concatenado-executado). Pronto quando esses casos forem ok (falham hoje), sem a interrupção continuar ruleid e matches(".*") não limpar. Objetivo do João (15/12): mover o benchmark OWASP Java (recall de validação 90,2; falso positivo 21,4). Padrão geral, sem ajustar ao benchmark; não ler calibracao/. A CI roda Opengrep --taint-intrafile: medir com ele (versão e SHA do Dockerfile) e manter paridade com o Semgrep.

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 15 · versão f5a279666ff4
- Entrou no stage: 2026-12-17T06:18:31.936746+00:00
- No Sentinel: sem PR
- Arquivos (2): `audit-rules/packs/core-security/rules/sentinel-injection.yml`, `audit-rules/packs/core-security/tests/sentinel-injection.java`
- Testes que passaram: 2/2
- Depois: recall de validação 90.2, falso positivo 21.4, duplicação 0.0
- Sem número: nenhuma
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-078/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-078` ou `python -m enxame rejeitar L-078 --motivo "..."`
