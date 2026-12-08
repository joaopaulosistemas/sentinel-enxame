# Stage: propostas esperando o CEO

Atualizado em 2026-12-08T10:06:52.271118+00:00. 8 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-050 · RoleAuthorizationFilter (security/RoleAuthorizationFilter.java:30-46, 5 ramos: OIDC desligado, OPTIONS, rota PUBLIC, anônimo 401, papel insuficiente 403) não tem teste unitário: grep em audit-api/src/test não acha a classe; os ramos 401 e 403 só rodam ponta a ponta em .github/workflows/login-keycloak.yml. Pronto quando RoleAuthorizationFilterTest cobrir: OIDC desligado, OPTIONS e PUBLIC não abortam; anônimo gera 401; papel de leitura em rota ADMIN gera 403 mencionando sentinel-admin; executor em rota de executor passa. Só teste novo (eixo 5, controle de acesso). Fonte: caçador integracao-operacao 07/12

- Área: integracao-operacao · agente: trabalhador-integracao-operacao-1 · onda 5 · versão c884f5d69add
- Entrou no stage: 2026-12-08T06:06:45.997754+00:00
- Arquivos (1): `audit-api/src/test/java/com/sentinel/audit/security/RoleAuthorizationFilterTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-050/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-050` ou `python -m enxame rejeitar L-050 --motivo "..."`

## 2. L-052 · Falso positivo em sentinel-spring-requestbody-sem-valid: o regex (core-spring/rules/sentinel-spring-codigo.yml:23) só aceita '@Valid ' com um espaço antes de @RequestBody; medido com Semgrep 1.188, disparou em 8 de 9 casos válidos (comentário, dois espaços, @Valid na linha anterior, @jakarta.validation.Valid, @Validated(Grupo.class), @RequestBody @jakarta.validation.Valid, @RequestBody(required = false) @Valid, texto em string); o teste (tests/sentinel-spring-codigo.java:25-35) só cobre a forma com um espaço. Pronto quando esses casos entrarem como ok: em tests/sentinel-spring-codigo.java e scripts/testar-pacote.py audit-rules/packs/core-spring falhar antes e passar depois, sem perder o ruleid: da linha 26. Fonte: caçador regras-precisao 08/12, medição com Semgrep sobre arquivo de prova

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 6 · versão 90c3437cd115
- Entrou no stage: 2026-12-08T06:14:24.487344+00:00
- Arquivos (2): `audit-rules/packs/core-spring/rules/sentinel-spring-codigo.yml`, `audit-rules/packs/core-spring/tests/sentinel-spring-codigo.java`
- Testes que passaram: 4/4
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-052/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-052` ou `python -m enxame rejeitar L-052 --motivo "..."`

## 3. L-054 · arq-angular-nx ui-sem-acesso-a-dados conta a mesma violação várias vezes e casa em comentário: o forbid (architecture.yml:29, @angular/common/http|\bHttpClient\b|@ngrx/) não é preso ao import, e ArchConventions.java:60-67 gera um finding por casamento (até 20 por arquivo); medido: comentário + import + parâmetro de construtor dão 4 findings para 1 violação; o teste atual esconde isso porque ruleIds usa distinct() (ArchitecturePolicyAnalyzerTest.java:575). Pronto quando um caso novo em arq-angular-nx/tests/ com esperado de 1 achado (a linha do import) e ok: no comentário, rodado pelo ArchitecturePackCasesTest sem editá-lo, falhar antes e passar depois. Risco médio: muda contagem e score. Fonte: caçador arquitetura-dashboard 08/12

- Área: arquitetura-dashboard · agente: trabalhador-arquitetura-dashboard-1 · onda 6 · versão 045a670760fd
- Entrou no stage: 2026-12-08T06:14:24.487344+00:00
- Arquivos (9): `audit-rules/packs/arq-angular-nx/architecture.yml`, `audit-rules/packs/arq-angular-nx/tests/ui-com-http-contado-uma-vez/.gitignore`, `audit-rules/packs/arq-angular-nx/tests/ui-com-http-contado-uma-vez/README.md`, `audit-rules/packs/arq-angular-nx/tests/ui-com-http-contado-uma-vez/esperado.txt`, `audit-rules/packs/arq-angular-nx/tests/ui-com-http-contado-uma-vez/libs/loja/ui-lista/src/lista.ts`, `audit-rules/packs/arq-angular-nx/tests/ui-sem-acesso-a-dados-so-em-comentario/.gitignore`, `audit-rules/packs/arq-angular-nx/tests/ui-sem-acesso-a-dados-so-em-comentario/README.md`, `audit-rules/packs/arq-angular-nx/tests/ui-sem-acesso-a-dados-so-em-comentario/esperado.txt`, `audit-rules/packs/arq-angular-nx/tests/ui-sem-acesso-a-dados-so-em-comentario/libs/loja/ui-lista/src/lista.ts`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-054/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-054` ou `python -m enxame rejeitar L-054 --motivo "..."`

## 4. L-057 · RunText.fitColumns (service/RunText.java:52-61) corta 8 campos mas não confidenceReason (coluna confidence_reason varchar 300, V1__baseline.sql:158) nem aiRecommendation (2000, Finding.java:77), embora o javadoc (:49) prometa que nenhum campo estoura; FindingConfidence.java:103 monta o motivo com parte fixa de 149 a 172 caracteres mais nomes de classe/arquivo, então um nome com mais de ~128 caracteres derruba a transação inteira (AuditRunStore.java:202-207). Pronto quando RunTextTest com confidenceReason de 400 caracteres e aiRecommendation de 2500 exigir <=300 e <=2000 terminando em reticências após fitColumns (hoje ficam 400 e 2500). Fonte: caçador backend-qualidade 08/12

- Área: backend-qualidade · agente: trabalhador-backend-qualidade-1 · onda 6 · versão 3c6a16e6d032
- Entrou no stage: 2026-12-08T06:14:24.487344+00:00
- Arquivos (2): `audit-api/src/main/java/com/sentinel/audit/service/RunText.java`, `audit-api/src/test/java/com/sentinel/audit/service/RunTextTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-057/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-057` ou `python -m enxame rejeitar L-057 --motivo "..."`

## 5. L-043 · Quatro regras ERROR de segurança saem sem remediação porque RemediationCatalog casa por ruleId.contains(chave) (pack/RemediationCatalog.java:41) e nenhuma chave de core-security/remediation/remediation.yml casa: sentinel-jdbc-senha-fixa (rules/sentinel-java-extras.yml:329), sentinel-spring-oauth-segredo-fixo (:347), sentinel-spring-usuario-memoria-senha-fixa (:367) e sentinel-node-node-serialize-unserialize (rules/sentinel-node.yml:935). Pronto quando um teste novo percorrer todas as regras severity ERROR dos packs e exigir RemediationCatalog.find(ruleId) != null (falha hoje para esses 4 ids) e as 4 entradas tiverem summary, before, after e refs revisados contra OWASP/CWE. Eixo 6 do PLACAR. Fonte: caçador regras-precisao, 07/12

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 6 · versão b89609fbe52e
- Entrou no stage: 2026-12-08T06:22:29.851507+00:00
- Arquivos (2): `audit-rules/packs/core-security/remediation/remediation.yml`, `scripts/test_testar_pacote.py`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-043/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-043` ou `python -m enxame rejeitar L-043 --motivo "..."`

## 6. L-055 · Visão geral mostra '0 em execução' e esconde os pedidos do Claude quando a API falha: OverviewPage.tsx:220 lê só {data} de useRecentAudits(20), a linha 238 usa recent ?? [] e as linhas 67-70 exibem 0/nenhuma auditoria; usePendingClaude.ts:28-29 conta consulta com erro como 0 e o PendingClaudeNotice (OverviewPage.tsx:136) some; só useSystems tem tela de erro (:231). Pronto quando OverviewPage.test.tsx com /api/v1/audits devolvendo 500 esperar KPI 'indisponível' (ou '-') e não '0' (falha hoje), e o aviso do Claude indicar erro em vez de sumir. Reaproveitar o padrão de erro da L-049 se couber. Fonte: caçador arquitetura-dashboard 08/12

- Área: arquitetura-dashboard · agente: trabalhador-arquitetura-dashboard-1 · onda 6 · versão 7d527eea15e4
- Entrou no stage: 2026-12-08T06:22:29.851507+00:00
- Arquivos (4): `audit-dashboard/src/hooks/usePendingClaude.test.ts`, `audit-dashboard/src/hooks/usePendingClaude.ts`, `audit-dashboard/src/pages/Overview/OverviewPage.test.tsx`, `audit-dashboard/src/pages/Overview/OverviewPage.tsx`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-055/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-055` ou `python -m enxame rejeitar L-055 --motivo "..."`

## 7. L-058 · Falso positivo em sentinel-cert-wait-fora-de-loop: a regra (java-cert-sonar/rules/sentinel-cert-sonar-java.yml:105-113) só aceita while e do-while como laço; medido com Semgrep 1.188, 'for (;;) { synchronized(lock){ lock.wait(); } }' é acusado, embora a CERT THI03-J citada pela própria regra só exija que wait() fique dentro de um laço, de qualquer tipo. Pronto quando ok: para wait() dentro de for(;;) e de for(...) em tests/sentinel-cert-sonar-java.java (mantendo o ruleid: do if, linha 65) fizer scripts/testar-pacote.py audit-rules/packs/java-cert-sonar falhar antes e passar depois. Fonte: caçador regras-precisao 08/12, medição com Semgrep

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 6 · versão bd1ae4a6fd70
- Entrou no stage: 2026-12-08T06:25:35.812112+00:00
- Arquivos (3): `audit-rules/packs/java-cert-sonar/remediation/remediation.yml`, `audit-rules/packs/java-cert-sonar/rules/sentinel-cert-sonar-java.yml`, `audit-rules/packs/java-cert-sonar/tests/sentinel-cert-sonar-java.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-058/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-058` ou `python -m enxame rejeitar L-058 --motivo "..."`

## 8. L-059 · Falso negativo de SQL injection (CWE-89) na regra MyBatis de anotação: o regex (core-persistencia/rules/sentinel-mybatis-anotacao.yml:21) só aceita string simples ou concatenada; medido com Semgrep 1.188, só 1 de 5 formas com ${} casou: não casam @Select({"...", "WHERE x='${n}'"}) (array), @Select(value = "...${col}"), text block """...${n}""" e @Update(value={...${id}}); o teste (tests/sentinel-mybatis-anotacao.java) só cobre string simples e concatenada. Pronto quando 4 ruleid: novos (array, value=, text block, @Update com array) e 1 ok: (array só com #{}) fizerem scripts/testar-pacote.py audit-rules/packs/core-persistencia falhar antes e passar depois. Fonte: caçador regras-precisao 08/12, medição com Semgrep

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 6 · versão 3b4b90f72ee7
- Entrou no stage: 2026-12-08T06:32:40.277193+00:00
- Arquivos (2): `audit-rules/packs/core-persistencia/rules/sentinel-mybatis-anotacao.yml`, `audit-rules/packs/core-persistencia/tests/sentinel-mybatis-anotacao.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-059/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-059` ou `python -m enxame rejeitar L-059 --motivo "..."`
