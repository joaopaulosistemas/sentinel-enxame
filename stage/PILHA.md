# Stage: propostas esperando o CEO

Atualizado em 2026-12-17T14:15:34.501036+00:00. 3 proposta(s) na pilha, da mais antiga para a mais nova.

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

## 2. L-073 · fixedIn do OSV vem da primeira faixa, não da faixa da versão instalada: deps/OsvClient.java:198-213 devolve o primeiro evento fixed do primeiro affected e ignora introduced e dep.version(); com faixas [0,2.12.6.1) e [2.13.0,2.13.2.1) e dependência 2.13.1 a remediação diz 'Atualize para 2.12.6.1' (rebaixamento; OWASPDependencyAnalyzer.java:169). Pronto quando OsvClientTest exigir 2.13.2.1 nesse caso (hoje 2.12.6.1) e o teste existente (:56/:62) seguir verde. Exige JUnit. Fonte: caçador profundidade 11/12

- Área: profundidade · agente: trabalhador-profundidade-1 · onda 16 · versão 063713451e0b
- Entrou no stage: 2026-12-17T14:09:14.307606+00:00
- No Sentinel: sem PR
- Arquivos (4): `audit-api/src/main/java/com/sentinel/audit/analyzer/deps/OsvClient.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/deps/OsvVulnerability.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/deps/ReleaseVersion.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/deps/OsvClientTest.java`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-073/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-073` ou `python -m enxame rejeitar L-073 --motivo "..."`

## 3. L-074 · yarn.lock e pnpm-lock.yaml ignorados: deps/DependencyExtractor.java:116-131 não lê esses lockfiles e cai em fromPackageJson (só diretas, com o limite inferior da faixa, :65), enquanto HygieneAnalyzer.java:82 os considera lockfiles válidos; OSV, política de componentes e SBOM perdem as transitivas. Pronto quando DependencyExtractorTest com package.json (lodash ^4.0.0) e yarn.lock v1 resolvendo lodash 4.17.20 e minimist 1.2.5 devolver as duas com versões exatas (hoje só lodash 4.0.0); idem pnpm-lock.yaml v9 se houver leitor YAML já no pom (sem dependência nova). Exige JUnit. Fonte: caçador profundidade 11/12

- Área: profundidade · agente: trabalhador-profundidade-1 · onda 17 · versão 2fbc7e9eca11
- Entrou no stage: 2026-12-17T14:15:34.501036+00:00
- No Sentinel: sem PR
- Arquivos (4): `audit-api/src/main/java/com/sentinel/audit/analyzer/deps/DependencyExtractor.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/deps/PnpmLockReader.java`, `audit-api/src/main/java/com/sentinel/audit/analyzer/deps/YarnLockReader.java`, `audit-api/src/test/java/com/sentinel/audit/analyzer/deps/DependencyExtractorTest.java`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-074/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-074` ou `python -m enxame rejeitar L-074 --motivo "..."`
