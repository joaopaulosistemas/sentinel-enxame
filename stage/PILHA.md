# Stage: propostas esperando o CEO

Atualizado em 2026-12-14T17:21:33.951501+00:00. 2 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-071 · audit-cli sem timeout de requisição: AuditCli.java:72-74 só define connectTimeout e os HttpRequest.newBuilder() (:340, :351, :386, :408) não chamam .timeout(...); com API que aceita a conexão e não responde, send bloqueia para sempre (o limite de 15 min, :62, só conta entre consultas). CLAUDE.md do Sentinel exige timeout em toda chamada remota. Pronto quando AuditCliTest com HttpServer que não responde em /api/v1/audits/{id} e timeout configurável baixo fizer run devolver erro (2 ou 3) em poucos segundos (hoje trava / estoura @Timeout). Exige JUnit. Fonte: caçador integracao-operacao 11/12

- Área: integracao-operacao · agente: trabalhador-integracao-operacao-1 · onda 11 · versão f703dbb361c8
- Entrou no stage: 2026-12-14T16:02:46.490067+00:00
- No Sentinel: sem PR
- Arquivos (3): `audit-cli/src/main/java/com/sentinel/audit/cli/AuditCli.java`, `audit-cli/src/main/java/com/sentinel/audit/cli/DeadlineHttp.java`, `audit-cli/src/test/java/com/sentinel/audit/cli/AuditCliTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação 0.0
- Sem número: recall_validacao_depois, falso_positivo_depois
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-071/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-071` ou `python -m enxame rejeitar L-071 --motivo "..."`

## 2. L-070 · Tendência ISO lê o banco duas vezes por ponto (N+1, até 60 pontos) [recria L-067 na área certa]: SystemViews.java:65,67 chama runCatalog.require e findingCatalog.byRun a cada ponto (ISO_TREND_MAX_POINTS=60, :59; comentário :58); FindingCatalog.byRuns (:24) já faz em lote (auditoria sem achados não aparece no mapa: usar getOrDefault). RunCatalog não tem busca por lista: manter require por ponto. Pronto quando SystemViewsTest com catálogos falsos que contam chamadas mostrar 3 pontos com byRun 0 vezes e byRuns 1 vez e notas iguais às de hoje (falha hoje). Exige JUnit. Fonte: caçador backend-qualidade 11/12

- Área: integracao-operacao · agente: trabalhador-integracao-operacao-1 · onda 12 · versão ed48a74c8de7
- Entrou no stage: 2026-12-14T17:17:59.271540+00:00
- No Sentinel: sem PR
- Arquivos (2): `audit-api/src/main/java/com/sentinel/audit/resource/SystemViews.java`, `audit-api/src/test/java/com/sentinel/audit/resource/SystemViewsTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-070/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-070` ou `python -m enxame rejeitar L-070 --motivo "..."`
