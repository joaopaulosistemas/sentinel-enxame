# Stage: propostas esperando o CEO

Atualizado em 2026-12-14T13:22:37.954923+00:00. 8 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-051 · Teste de carga k6 com limites de latência (eixo 8): PLACAR.md:23 exige teste de carga com limites e PLACAR.md:46 mantém o item aberto; busca por k6, gatling e jmeter no Sentinel não acha arquivo algum. Pronto quando existir deploy/carga/k6-api.js com thresholds (http_req_duration p(95) e http_req_failed<1%) sobre /q/health e GET /api/v1/audits, deploy/carga/README.md com os mesmos números, e um unittest em deploy/carga/testes/ que falha antes (arquivo ausente) e confere thresholds e README depois. Rodar no CI exige workflow novo: pedido ao João, fora desta lacuna. Fonte: caçador integracao-operacao 07/12

- Área: integracao-operacao · agente: trabalhador-integracao-operacao-1 · onda 8 · versão c728c28e3f4f
- Entrou no stage: 2026-12-11T17:15:44.969247+00:00
- No Sentinel: sem PR
- Arquivos (3): `deploy/carga/README.md`, `deploy/carga/k6-api.js`, `deploy/carga/testes/test_carga_k6.py`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-051/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-051` ou `python -m enxame rejeitar L-051 --motivo "..."`

## 2. L-056 · Evidência corrompida aparece como lida: PlanChecks.java:36-38 devolve lista vazia com JSON inválido e CoverageChecks.java:74-75 faz o mesmo com XML JaCoCo inválido; depois EvidenceAnalyzer.java:91 faz read.add(fileName) e a nota diz 'leu 1: plano.json' sem achado, como se o plano estivesse saudável (o catch da linha 92 já sabe registrar como ignorado). Pronto quando EvidenceTest com .sentinel/evidence/plano.json contendo '{quebrado' (e um jacoco.xml inválido) exigir a nota 'ignorou 1: plano.json (não foi possível ler)' em vez de 'leu' (falha hoje). Fonte: caçador profundidade 08/12

- Área: profundidade · agente: trabalhador-profundidade-1 · onda 8 · versão 4ccb30e65f8a
- Entrou no stage: 2026-12-11T17:15:44.969247+00:00
- No Sentinel: PR #497 (rascunho)
- Arquivos (4): `audit-api/src/main/java/com/sentinel/audit/analyzer/evidence/CoverageChecks.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/evidence/EvidenceAnalyzer.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/evidence/PlanChecks.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/evidence/EvidenceTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-056/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-056` ou `python -m enxame rejeitar L-056 --motivo "..."`

## 3. L-064 · Detalhe do sistema mostra 'Nenhuma auditoria encontrada' quando a API falha: SystemDetailPage.tsx:371 lê só {data,isLoading} de useAuditRuns; com 500 runs vira [] (:390), RunsBody diz 'Nenhuma auditoria encontrada.' (:177) e 'Atualizado agora' (:193). Pronto quando SystemDetailPage.test.tsx com /audits devolvendo 500 exigir alerta de erro e ausência dos dois textos (falha hoje). Pode reaproveitar LoadError (components/EngineRulesParts.tsx:25). Exige npm/Vitest. Fonte: caçador arquitetura-dashboard 11/12

- Área: arquitetura-dashboard · agente: trabalhador-arquitetura-dashboard-1 · onda 9 · versão a5984e7d25a6
- Entrou no stage: 2026-12-11T17:24:32.701666+00:00
- No Sentinel: PR #495 (rascunho)
- Arquivos (2): `audit-dashboard/src/pages/SystemDetail/SystemDetailPage.test.tsx`, `audit-dashboard/src/pages/SystemDetail/SystemDetailPage.tsx`
- Testes que passaram: 3/3
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-064/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-064` ou `python -m enxame rejeitar L-064 --motivo "..."`

## 4. L-066 · Veredito humano grava ruleId/filePath sem trim, mas remove e list aplicam trim: HumanVerdictService.java:44-46 usa request.ruleId()/filePath() crus (só reviewer passa por trim, :40); remove (:69) e list (:74) usam trim. Veredito salvo com 'r1 ' não é apagado (DELETE 204 silencioso) e 'r1'/'r1 ' viram duas linhas. Pronto quando HumanVerdictServiceTest (repositório em memória) provar que salvar ' r1 ' e remove('r1',...) não deixa nada e que 'r1' e 'r1 ' deixam uma linha só (falham hoje). Exige JUnit. Fonte: caçador backend-qualidade 11/12

- Área: backend-qualidade · agente: trabalhador-backend-qualidade-1 · onda 9 · versão 9d9f5b6f252b
- Entrou no stage: 2026-12-11T17:24:32.701666+00:00
- No Sentinel: PR #499 (rascunho)
- Arquivos (2): `audit-api/src/main/java/com/sentinel/audit/service/HumanVerdictService.java`, `audit-api/src/test/java/com/sentinel/audit/service/HumanVerdictServiceTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-066/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-066` ou `python -m enxame rejeitar L-066 --motivo "..."`

## 5. L-068 · sentinel-quarkus-segredo-em-properties (ERROR, CWE-798) acusa toda chave com token/secret/credentials: o regex em core-quarkus/rules/sentinel-quarkus-config.yml:4 só exclui -claim; medido com Semgrep 1.189: 9 chaves sem segredo do Quarkus OIDC (ex.: quarkus.oidc.token.lifespan-grace=10, token.issuer=https://..., credentials.client-secret.method=post, authentication.verify-access-token=true) são acusadas. Pronto quando essas linhas entrarem como ok: em tests/sentinel-quarkus-config.properties (conferir as chaves no guia oficial OIDC do Quarkus) e as linhas 3, 9 e 15 continuarem ruleid: (falha hoje). Exige Semgrep. Fonte: caçador regras-precisao 11/12

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 9 · versão 39253f4db1ba
- Entrou no stage: 2026-12-11T17:24:32.701666+00:00
- No Sentinel: sem PR
- Arquivos (2): `audit-rules/packs/core-quarkus/rules/sentinel-quarkus-config.yml`, `audit-rules/packs/core-quarkus/tests/sentinel-quarkus-config.properties`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-068/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-068` ou `python -m enxame rejeitar L-068 --motivo "..."`

## 6. L-061 · SarifAnalyzer perde a regra em tool.extensions, ignora ruleIndex e não decodifica a URI: o mapa de regras (analyzer/SarifAnalyzer.java:310) só lê tool.driver.rules e a busca (:379-380) só usa ruleId/rule.id, ignorando ruleIndex e rule.toolComponent.index (SARIF 2.1.0 OASIS 3.27.6-3.27.7; o GitHub documenta tool.extensions[] com rules[]), então CWE, security-severity e helpUri vêm nulos e resultado só com ruleIndex é descartado; relativeUri (:564-578) não faz percent-decoding de artifactLocation.uri (SARIF 3.4.3). Pronto quando SarifAnalyzerTest provar: regra em extensions[0].rules com CWE-89 e security-severity 9.8 referenciada por rule.toolComponent.index sai com cveId=CWE-89 e CRITICAL; resultado só com ruleIndex:0 vira achado; uri src/main/java/Caf%C3%A9.java vira filePath com Café.java (os três falham hoje). Exige JUnit. Fonte: caçador profundidade 08/12; https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support

- Área: profundidade · agente: trabalhador-profundidade-1 · onda 9 · versão 9d8a8ce36ed8
- Entrou no stage: 2026-12-11T17:30:50.638391+00:00
- No Sentinel: PR #498 (rascunho)
- Arquivos (4): `audit-api/src/main/java/com/sentinel/audit/analyzer/SarifAnalyzer.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/SarifFlow.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/SarifRules.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/SarifAnalyzerTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-061/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-061` ou `python -m enxame rejeitar L-061 --motivo "..."`

## 7. L-065 · DiffSummary fica carregando para sempre, SuppressionsList some e AuditHistoryChart diz 'primeira auditoria' quando a consulta falha: DiffSummary.tsx:26,31-32 ignora error; SuppressionsList.tsx:51,55 devolve null; AuditHistoryChart.tsx:169,190 mostra texto falso. Pronto quando DiffSummary.test.tsx e SuppressionsList.test.tsx (novos) e AuditHistoryChart.test.tsx, com a consulta rejeitando, exigirem role=alert e ausência do esqueleto/contêiner vazio/texto 'primeira auditoria' (falham hoje); incluir casos sem baseline e lista vazia. Exige npm/Vitest. Fonte: caçador arquitetura-dashboard 11/12

- Área: arquitetura-dashboard · agente: trabalhador-arquitetura-dashboard-1 · onda 10 · versão f85e99525c5d
- Entrou no stage: 2026-12-11T17:30:50.638391+00:00
- No Sentinel: PR #496 (rascunho)
- Arquivos (6): `audit-dashboard/src/components/AuditHistoryChart.test.tsx`, `audit-dashboard/src/components/AuditHistoryChart.tsx`, `audit-dashboard/src/components/DiffSummary.test.tsx`, `audit-dashboard/src/components/DiffSummary.tsx`, `audit-dashboard/src/components/SuppressionsList.test.tsx`, `audit-dashboard/src/components/SuppressionsList.tsx`
- Testes que passaram: 3/3
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-065/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-065` ou `python -m enxame rejeitar L-065 --motivo "..."`

## 8. L-069 · ARG com segredo no Dockerfile sai como dois achados ERROR: core-iac/rules/sentinel-dockerfile-extras.yml:32 (segredo-em-arg) e sentinel-dockerfile.yml:52 (segredo-em-env, regex (ENV|ARG)) casam a mesma linha; medido: ARG API_TOKEN=abc123456 gera os dois; core-iac/dedup.yml não tem tópico para eles. Pronto quando tests/sentinel-dockerfile-extras.dockerfile tiver '# ok: sentinel-docker-segredo-em-env' sobre o ARG DB_PASSWORD=admin123 (linha 11) e passar (falha hoje), tirando ARG da regra de ENV ou criando tópico no dedup.yml coberto por scripts/test_dedup.py. Exige Semgrep. Fonte: caçador regras-precisao 11/12

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 10 · versão dcf2bc0c1739
- Entrou no stage: 2026-12-11T17:30:50.638391+00:00
- No Sentinel: PR #500 (rascunho)
- Arquivos (2): `audit-rules/packs/core-iac/rules/sentinel-dockerfile.yml`, `audit-rules/packs/core-iac/tests/sentinel-dockerfile.dockerfile`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-069/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-069` ou `python -m enxame rejeitar L-069 --motivo "..."`
