# Stage: propostas esperando o CEO

Atualizado em 2026-12-15T14:22:35.965025+00:00. 2 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-077 · Conversão para número não limpa o dado em injeção: sentinel-injection.yml:98-99 e :267-268 só listam parse*; Integer.valueOf dispara SQL e cmdi, e parseInt/parseLong dispara em XSS, LDAP, XPath e path (falso positivo medido); sentinel-taint.yml:326 já tem a forma completa com valueOf. Pronto quando houver um ok por regra afetada que falha hoje, com os ruleid atuais mantidos. Objetivo do João (15/12): mover o benchmark OWASP Java (recall de validação 90,2; falso positivo 21,4). Padrão geral, sem ajustar ao benchmark; não ler calibracao/. A CI roda Opengrep --taint-intrafile: medir com ele (versão e SHA do Dockerfile) e manter paridade com o Semgrep.

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 14 · versão c9e3c20b9d1a
- Entrou no stage: 2026-12-15T14:19:57.620182+00:00
- No Sentinel: sem PR
- Arquivos (4): `audit-rules/packs/core-security/rules/sentinel-injection.yml`, `audit-rules/packs/core-security/rules/sentinel-taint.yml`, `audit-rules/packs/core-security/tests/sentinel-injection.java`, `audit-rules/packs/core-security/tests/sentinel-taint.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-077/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-077` ou `python -m enxame rejeitar L-077 --motivo "..."`

## 2. L-075 · audit-cli trata mal erro na consulta de status: AuditCli.java:414-420 (main a7be9bf) uma IOException isolada sai com 2 sem repetir, e 401/403/404 permanente segue consultando até o limite e sai 3 (timeout). Pronto quando AuditCliTest com HttpServer provar (falhando hoje): 1a consulta derruba a conexão e 2a responde COMPLETED => saída 0; 401 na consulta => saída 2 com uma única consulta. Repetição limitada, espera crescente com jitter. Exige JUnit. Fonte: caçador integracao-operacao 14/12

- Área: integracao-operacao · agente: trabalhador-integracao-operacao-1 · onda 14 · versão 2304a998e609
- Entrou no stage: 2026-12-15T14:22:35.965025+00:00
- No Sentinel: sem PR
- Arquivos (2): `audit-cli/src/main/java/com/sentinel/audit/cli/AuditCli.java`, `audit-cli/src/test/java/com/sentinel/audit/cli/AuditCliTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-075/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-075` ou `python -m enxame rejeitar L-075 --motivo "..."`
