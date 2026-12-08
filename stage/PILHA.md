# Stage: propostas esperando o CEO

Atualizado em 2026-12-08T02:06:45.672251+00:00. 8 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-040 · PUT /settings devolve 500 em vez de 400 para texto longo: AppSetting.setting_value tem 2000 (settings/AppSetting.java:21, V1__baseline.sql:32), mas SettingsCatalog.validateText (:87-98) só limita o default a 1000; OSV_URL, TRIVY_SCANNERS, PACKS_DISABLED e PACKS_TRUSTED_TOOL_PACKS passam com mais de 2000 e estouram no banco (SettingsResource:58 só captura IllegalArgumentException). Pronto quando SettingsCatalogTest provar que validate(OSV_URL, 'https://x/'+'a'*2100) devolve mensagem de erro (hoje null) e o PUT devolve 400. Fonte: caçador backend-qualidade, 07/12

- Área: backend-qualidade · agente: trabalhador-backend-qualidade-1 · onda 5 · versão 5b8c3fef0a11
- Entrou no stage: 2026-12-07T17:26:57.630404+00:00
- Arquivos (2): `audit-api/src/main/java/com/sentinel/audit/settings/SettingsCatalog.java`, `audit-api/src/test/java/com/sentinel/audit/settings/SettingsCatalogTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-040/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-040` ou `python -m enxame rejeitar L-040 --motivo "..."`

## 2. L-044 · Falso positivo e variante perdida em sentinel-compose-docker-sock: o regex /var/run/docker\.sock roda em qualquer *.yml/*.yaml e casa comentários e DOCKER_HOST: unix:///var/run/docker.sock de .gitlab-ci.yml (só .github/** é excluído), mas não casa o mount /run/docker.sock (audit-rules/packs/core-iac/rules/sentinel-compose-k8s.yml:21,28); os testes só têm 1 positivo (tests/sentinel-compose-k8s.yml:9) e 1 negativo sem socket (negativos.yml:7). Pronto quando scripts/testar-pacote.py audit-rules/packs/core-iac falhar antes e passar depois com ruleid: '- /run/docker.sock:/var/run/docker.sock' e dois ok: (linha comentada com # e DOCKER_HOST em .gitlab-ci). Fonte: caçador regras-precisao, 07/12

- Área: regras-precisao · agente: trabalhador-regras-precisao-2 · onda 5 · versão 506874cf3622
- Entrou no stage: 2026-12-07T17:26:57.630404+00:00
- Arquivos (3): `audit-rules/packs/core-iac/rules/sentinel-compose-k8s.yml`, `audit-rules/packs/core-iac/tests/sentinel-compose-k8s.negativos.yml`, `audit-rules/packs/core-iac/tests/sentinel-compose-k8s.yml`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-044/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-044` ou `python -m enxame rejeitar L-044 --motivo "..."`

## 3. L-045 · Falso positivo em arq-frontend-fsd shared-sem-regra-de-negocio: o forbid (architecture.yml:39) usa (?i)\b(?:class|function|const)\s+\w*(?:...|Order|...)\w*, que casa const borderRadius, const sortOrder e function reorderItems em src/shared (UI base e tokens), e não há caso de teste (grep em ArchitecturePackCasesTest.java vazio). Pronto quando ArchitecturePackCasesTest tiver negativo (const borderRadius = 4; function sortOrder() em src/shared sem achado) e positivos (class Pedido, const Order, PedidoService com achado), falhando antes e passando depois. Fonte: caçador arquitetura-dashboard, 07/12

- Área: arquitetura-dashboard · agente: trabalhador-arquitetura-dashboard-1 · onda 5 · versão 8eec16a10ae0
- Entrou no stage: 2026-12-07T17:26:57.630404+00:00
- Arquivos (10): `audit-api/src/test/java/com/sentinel/audit/analyzer/ArchitecturePackCasesTest.java`, `audit-rules/packs/arq-frontend-fsd/architecture.yml`, `audit-rules/packs/arq-frontend-fsd/tests/shared-com-regra-de-negocio/.gitignore`, `audit-rules/packs/arq-frontend-fsd/tests/shared-com-regra-de-negocio/README.md`, `audit-rules/packs/arq-frontend-fsd/tests/shared-com-regra-de-negocio/esperado.txt`, `audit-rules/packs/arq-frontend-fsd/tests/shared-com-regra-de-negocio/src/shared/lib/negocio.ts`, `audit-rules/packs/arq-frontend-fsd/tests/shared-sem-regra-de-negocio-falso-positivo/.gitignore`, `audit-rules/packs/arq-frontend-fsd/tests/shared-sem-regra-de-negocio-falso-positivo/README.md`, `audit-rules/packs/arq-frontend-fsd/tests/shared-sem-regra-de-negocio-falso-positivo/esperado.txt`, `audit-rules/packs/arq-frontend-fsd/tests/shared-sem-regra-de-negocio-falso-positivo/src/shared/lib/tokens.ts`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-045/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-045` ou `python -m enxame rejeitar L-045 --motivo "..."`

## 4. L-041 · N+1 em RuleQualityService.compute: o laço por sistema (service/RuleQualityService.java:76-84) chama suppressionRepository.findBySystemId a cada volta, e o repositório só tem a versão por um sistema (FindingSuppressionRepository.java:14-15), enquanto os findings já vêm em lote. Criar findBySystemIds. Pronto quando um teste com repositório contador e 50 sistemas exigir 1 consulta de supressões (hoje 50) e compute() devolver resultado idêntico ao atual. Item do PLACAR eixo 9 (o N+1 do AuditScheduler foi refutado: já usa findLastStartedBySystem em lote, AuditScheduler.java:104). Fonte: caçador backend-qualidade, 07/12

- Área: backend-qualidade · agente: trabalhador-backend-qualidade-2 · onda 5 · versão 3def914a368f
- Entrou no stage: 2026-12-07T17:29:07.865243+00:00
- Arquivos (3): `audit-api/src/main/java/com/sentinel/audit/repository/FindingSuppressionRepository.java`, `audit-api/src/main/java/com/sentinel/audit/service/RuleQualityService.java`, `audit-api/src/test/java/com/sentinel/audit/service/RuleQualityServiceTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-041/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-041` ou `python -m enxame rejeitar L-041 --motivo "..."`

## 5. L-042 · Snippet e descrição sem limite estouram a coluna de 2000 (Finding.java:48,57): SemgrepMapper.toFinding grava description=message (:41) e codeSnippet=extra.lines (:46) sem cortar, e SarifAnalyzer grava snippet.text sem cortar (:400-402); o setter não trunca (Finding.java:162,186). Linha minificada ou mensagem longa pode derrubar o persist do lote. Pronto quando testes em SemgrepAnalyzerTest e SarifAnalyzerTest com lines/snippet.text de 5000 caracteres exigirem getCodeSnippet().length() <= 2000 terminando em reticências (hoje 5000). Fonte: caçador profundidade, 07/12

- Área: profundidade · agente: trabalhador-profundidade-1 · onda 5 · versão fbf032ba7204
- Entrou no stage: 2026-12-07T17:29:07.865243+00:00
- Arquivos (4): `audit-api/src/main/java/com/sentinel/audit/analyzer/SarifAnalyzer.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/SemgrepMapper.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/SarifAnalyzerTest.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/SemgrepAnalyzerTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-042/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-042` ou `python -m enxame rejeitar L-042 --motivo "..."`

## 6. L-049 · Estado de erro mostra vazio falso no dashboard: RecentAudits.tsx:74 lê só {data,isLoading} de useRecentAudits e, com a API fora, exibe 'Nenhuma auditoria ainda' (linha 67); TrendChart.tsx:98 faz o mesmo com useTrend e exibe 'Nenhuma auditoria concluída ainda' (linha 114); nenhum dos dois tem teste. Pronto quando RecentAudits.test.tsx e TrendChart.test.tsx provarem que com a consulta rejeitando aparece alerta de erro e NÃO o texto de vazio (falha hoje), mais os casos vazio, 1 ponto e 2+ pontos. Reaproveitar LoadError (EngineRulesParts.tsx:25). Fonte: caçador arquitetura-dashboard 07/12

- Área: arquitetura-dashboard · agente: trabalhador-arquitetura-dashboard-1 · onda 5 · versão 437c8931f2d2
- Entrou no stage: 2026-12-07T18:14:55.711144+00:00
- Arquivos (4): `audit-dashboard/src/components/RecentAudits.test.tsx`, `audit-dashboard/src/components/RecentAudits.tsx`, `audit-dashboard/src/components/TrendChart.test.tsx`, `audit-dashboard/src/components/TrendChart.tsx`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-049/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-049` ou `python -m enxame rejeitar L-049 --motivo "..."`

## 7. L-047 · FindingRefinement (service/FindingRefinement.java, 88 linhas, regra de segurança em onlyChangedFiles) e AuditExtras (54 linhas, falha de SBOM/mapa não derruba a auditoria) não têm teste: busca por nome em audit-api/src/test não acha nenhuma referência. Pronto quando FindingRefinementTest provar baseRef vazio devolve a lista igual, changed.files()==null mantém todos e filtra só os alterados, e AuditExtrasTest provar com store que lança exceção que saveSbom/saveContext não propagam e a completude é gravada mesmo se o mapa falhar. Só testes novos. Fonte: caçador backend-qualidade 07/12

- Área: backend-qualidade · agente: trabalhador-backend-qualidade-1 · onda 5 · versão c258c1534e62
- Entrou no stage: 2026-12-08T00:22:51.066295+00:00
- Arquivos (2): `audit-api/src/test/java/com/sentinel/audit/service/AuditExtrasTest.java`, `audit-api/src/test/java/com/sentinel/audit/service/FindingRefinementTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-047/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-047` ou `python -m enxame rejeitar L-047 --motivo "..."`

## 8. L-048 · SourceFiles.read corta em maxFiles antes de ordenar: structure/SourceFiles.java:75 interrompe o walk em out.size()>=maxFiles e o sort só vem na linha 39, então com mais de 20.000 arquivos o subconjunto analisado depende da ordem do disco (a própria nota da linha 39 diz que o relatório não pode variar) e o corte é silencioso; nenhum teste chama SourceFiles.read. Pronto quando SourceFilesTest, com 5 arquivos e maxFiles=3, devolver nas duas execuções os 3 primeiros por caminho (falha antes) e cobrir arquivo >1 MB, symlink e .d.ts excluídos. Fonte: caçador profundidade 07/12

- Área: profundidade · agente: trabalhador-profundidade-1 · onda 5 · versão 866238344445
- Entrou no stage: 2026-12-08T00:22:51.066295+00:00
- Arquivos (2): `audit-api/src/main/java/com/sentinel/audit/analyzer/structure/SourceFiles.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/structure/SourceFilesTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-048/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-048` ou `python -m enxame rejeitar L-048 --motivo "..."`
