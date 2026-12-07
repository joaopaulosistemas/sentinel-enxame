# Lacunas de construção de ferramentas SAST (regras, gate, saída padronizada)

Nota de método: as páginas foram lidas via WebFetch, que devolve resumo feito por modelo pequeno (não o texto bruto). Trechos entre aspas vêm desse resumo. Datas de recuperação em cache: de 2026-09 a 2026-12.

## Semgrep: teste de regras, metadados exigidos e critério de contribuição ao registry

### Takeaway
Semgrep testa regra por comentários de anotação em arquivo-alvo pareado pelo nome da regra: `ruleid` exige achado (guarda contra falso negativo), `ok` exige ausência (guarda contra falso positivo). Para entrar no registry, a regra precisa de teste com pelo menos um positivo e um negativo verdadeiros e, se for de segurança, de metadados de cwe/owasp/confidence/likelihood/impact.

### Cited Findings
- `ruleid: <rule-id>` espera achado na linha seguinte (protege contra falso negativo); `ok: <rule-id>` espera nenhum achado (protege contra falso positivo). — [Semgrep: testing rules](https://docs.semgrep.dev/writing-rules/testing-rules)
- `todoruleid` e `todook` marcam melhorias planejadas; o Semgrep não falha nessas linhas. — [Semgrep: testing rules](https://docs.semgrep.dev/writing-rules/testing-rules)
- Pareamento teste-regra por nome de arquivo e linguagem: `rules/detect-eval.yaml` pareia com `rules/detect-eval.py`; extensão `.test.yaml` existe para regras em YAML. — [Semgrep: testing rules](https://docs.semgrep.dev/writing-rules/testing-rules)
- Execução: `semgrep --test <dir>`; regras e alvos podem ficar em árvores separadas (`semgrep --test --config tests/rules/ tests/targets/`) com a mesma estrutura de subdiretórios. — [Semgrep: testing rules](https://docs.semgrep.dev/writing-rules/testing-rules)
- Teste de autofix: arquivo `<nome>.fixed.<ext>` com o resultado esperado; o Semgrep aplica o `fix` e compara, imprimindo diff de linhas em caso de divergência. — [Semgrep: testing rules](https://docs.semgrep.dev/writing-rules/testing-rules)
- `semgrep --validate --config <arquivo>` checa a regra (padrões duplicados, campos faltando); a página marca como experimental. — [Semgrep: testing rules](https://docs.semgrep.dev/writing-rules/testing-rules)
- Metadados obrigatórios para toda regra do registry: `technology`, `category`, `references`. — [Semgrep: contributing rules](https://docs.semgrep.dev/contributing/contributing-to-semgrep-rules-repository)
- Quando `category: security`, também: `cwe`, `owasp`, `confidence`, `likelihood`, `impact`, `subcategory`, `vulnerability_class`. — [Semgrep: contributing rules](https://docs.semgrep.dev/contributing/contributing-to-semgrep-rules-repository)
- Valores: `confidence`/`likelihood`/`impact` em HIGH, MEDIUM, LOW; `subcategory` em vuln, audit, secure default. Confidence HIGH significa "Security concern, with high true positives. Useful in CI/CD pipelines." — [Semgrep: contributing rules](https://docs.semgrep.dev/contributing/contributing-to-semgrep-rules-repository)
- Critério de contribuição: PR em semgrep/semgrep-rules com dois arquivos (regra YAML + teste), CLA assinado, aprovação de mantenedor e CI verde; namespace `<linguagem>/<framework>/<categoria>/$MAIS`. — [Semgrep: contributing rules](https://docs.semgrep.dev/contributing/contributing-to-semgrep-rules-repository)
- "The test file must contain at least one true positive and one true negative test case to be approved"; nome do teste igual ao da regra, exceto extensão. — [Semgrep: contributing rules](https://docs.semgrep.dev/contributing/contributing-to-semgrep-rules-repository)

### Inferences
- Para o Sentinel: o par positivo+negativo por regra, com anotação na própria linha do código-alvo, é o padrão de mercado mínimo; `todoruleid` dá um jeito de registrar falso negativo conhecido sem quebrar a CI.
- Os três eixos cwe/confidence/impact (mais likelihood) viram campos obrigatórios candidatos no esquema de regra do Sentinel, validados por teste.

### Gaps
- A página de testes não descreve saída de métricas (precisão/recall) do `semgrep --test`; não afirmo que exista.
- Não li a documentação de `semgrep-rules` no GitHub (CONTRIBUTING) nem critérios de rejeição além dos listados.

## SonarQube: quality gate, "new code" e condições do Sonar way

### Takeaway
O gate avalia condições sobre código novo ou geral; qualquer condição falha, o gate falha. O Sonar way aplica todas as condições ao código novo, para manter o padrão sem exigir pagar a dívida legada de uma vez.

### Cited Findings
- Quality gate é um conjunto de condições contra as quais o código é medido na análise; cada condição vale para código novo ou geral; uma falha reprova o gate. — [SonarQube: quality gates](https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)
- Sonar way (padrão, somente leitura) "focuses on keeping high quality standards for new code, rather than spending a lot of effort remediating old code"; todas as quatro condições são sobre código novo. — [SonarQube: quality gates](https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)
- Condições do Sonar way: zero novos issues (ou rating de Reliability/Security/Maintainability pior que A); Security Hotspots Reviewed < 100% reprova (métrica marcada como em descontinuação); cobertura em código novo < 80,0% reprova; duplicação em linhas novas > 3,0% reprova. — [SonarQube: quality gates](https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)
- "Fudge factor": condições de duplicação e cobertura são ignoradas até haver pelo menos 20 linhas novas; admin pode alterar. — [SonarQube: quality gates](https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)
- Em pull request, código novo é o que mudou em relação ao branch alvo, e só issues em código novo são reportados; só condições de código novo se aplicam a PR. — [SonarQube: about new code](https://docs.sonarsource.com/sonarqube-server/user-guide/about-new-code), [SonarQube: quality gates](https://docs.sonarsource.com/sonarqube-server/quality-standards-administration/managing-quality-gates/introduction-to-quality-gates)
- Opções de período de código novo: versão anterior (padrão, via `sonar.projectVersion`), número de dias (padrão 30, máximo 90), análise específica (só em branch), branch de referência (via dados do SCM). — [SonarQube: about new code](https://docs.sonarsource.com/sonarqube-server/user-guide/about-new-code)
- Racional "clean as you code": ao mexer em código antigo ao adicionar novo, limpar o novo melhora o todo gradualmente; três camadas: IDE, checagem em PR, análise de branch para prontidão de release. — [SonarQube: about new code](https://docs.sonarsource.com/sonarqube-server/user-guide/about-new-code)

### Inferences
- O gate do Sentinel pode adotar a mesma ideia: reprovar só por achados em linhas tocadas pela proposta (diff contra a main), mantendo o legado como relatório informativo. Isso casa com o fluxo de proposta em `propostas/L-NNN/`.
- O limiar mínimo de 20 linhas é um precedente contra gate instável em mudanças minúsculas.

### Gaps
- Não li a página "Quality standards and new code" que o resumo diz ser a definição canônica; a definição de new code vem da página about-new-code.
- Não verifiquei se as condições do Sonar way diferem entre edições/versões (Cloud x Server); a leitura foi do Server.

## SARIF 2.1.0: fingerprints, baselineState, suppressions e uso pelo GitHub code scanning

### Takeaway
SARIF prevê identidade estável de resultado por `fingerprints`/`partialFingerprints`, estado relativo ao baseline por `baselineState` e supressões por objeto `suppression`. O GitHub só usa `partialFingerprints` (em prática `primaryLocationLineHash`) para casar alertas entre execuções.

### Cited Findings
- Glossário: fingerprint é "stable value that can be used by a result management system to uniquely identify a result over time, even if a relevant artifact is modified"; result matching é determinar se dois resultados reportam a mesma condição. — [SARIF 2.1.0 §1.2](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)
- `fingerprints` (§3.27.16): valores string que devem ser iguais para resultados logicamente idênticos e diferentes para distintos, resistentes a mudanças como raiz do repositório ou número de linha; nomes versionados (ex.: `stableResultHash/v2`); na comparação usar a versão mais recente presente nos dois; produtores diretos de SARIF "SHOULD NOT populate" a propriedade. — [SARIF 2.1.0 §3.27.16](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)
- `partialFingerprints` (§3.27.17): cada valor "SHALL" ser string que contribui para a identidade estável e única; o sistema consumidor pode combinar por qualquer algoritmo. — [SARIF 2.1.0 §3.27.17](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)
- `baselineState` (§3.27.24): valores "new", "unchanged", "updated", "absent"; se presente em um resultado do run, "SHALL" estar em todos. — [SARIF 2.1.0 §3.27.24](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)
- Objeto `suppression` (§3.35): descreve pedido de suprimir resultado; `kind` é "inSource" ou "external"; `status` é "accepted", "underReview" ou "rejected"; `justification` é texto do usuário e deve ser exibido com cautela. — [SARIF 2.1.0 §3.35](https://docs.oasis-open.org/sarif/sarif/v2.1.0/sarif-v2.1.0.html)
- GitHub: usa `partialFingerprints` para detectar resultados logicamente idênticos; "Code scanning only uses the `primaryLocationLineHash`". — [GitHub: SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)
- Sem fingerprints no upload via API `/code-scanning/sarifs`, alertas aparecem mas "users may see duplicate alerts"; o `upload-sarif` action tenta preencher a partir dos arquivos-fonte. — [GitHub: SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)
- `ruleId` deve ser o mesmo entre análises; caminhos de arquivo inconsistentes criam alerta novo e fecham o antigo (duplicata). — [GitHub: SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)
- Alertas só aparecem nos checks de PR se todas as linhas do alerta estão no diff (linhas adicionadas ou editadas). — [GitHub: SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)
- `properties.precision` aceita very-high, high, medium, low e o GitHub ordena resultados por precisão; `properties.tags` serve de filtro. — [GitHub: SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)
- `security-severity` só em regras de segurança: acima de 9,0 critical, 7,0 a 8,9 high, 4,0 a 6,9 medium, 0,1 a 3,9 low; 0,0 ou fora da faixa é "sem severidade de segurança". `result.level` sobrescreve a severidade padrão da regra. — [GitHub: SARIF support](https://docs.github.com/en/code-security/code-scanning/integrating-with-code-scanning/sarif-support-for-code-scanning)

### Inferences
- Pela spec, um produtor como o Sentinel deveria emitir `partialFingerprints` (ex.: hash da linha primária normalizada + ruleId), e não `fingerprints`. Isso é inferência a partir de "SHOULD NOT populate" e do uso do GitHub.
- Para a supressão do Sentinel (aceite do João), `suppressions[].kind=external, status=accepted` mapeia o fluxo "aceito pelo humano"; `inSource` mapearia comentário no código.
- `baselineState` mapeia natural para novo/inalterado/ausente entre rodadas do enxame.

### Gaps
- Não achei na documentação do GitHub lida (trechos de 0 a 200.000 caracteres da página) texto sobre como `suppressions` e `baselineState` são tratados; não afirmo se o GitHub os honra. O resumo do WebFetch disse que não aparecem no trecho lido; a página tem 128.526 caracteres e li tudo, então provavelmente a página não os cita, mas isso é inferência.
- Não li o algoritmo de `primaryLocationLineHash` (o script `fingerprints.ts` do upload-sarif não foi aberto).
- A leitura da spec cobriu intervalos 0-100k e 270k-400k de 633k caracteres; o resto não foi lido.

## CodeQL: @precision, @security-severity e política por suíte

### Takeaway
`@precision` (low/medium/high/very-high) estima a fração de resultados que são verdadeiros positivos e, junto com a severidade, define exibição e inclusão em suítes; a suíte default só traz consultas de alta precisão, e as suítes extended/quality ampliam com precisão menor.

### Cited Findings
- `@precision` indica "the percentage of query results that are true positives"; combinado com `@problem.severity` determina como os resultados aparecem no GitHub. — [CodeQL: metadata](https://codeql.github.com/docs/writing-codeql-queries/metadata-for-codeql-queries/)
- Guia de estilo: precisão "broadly indicates the proportion of query results that are true positives, while also considering their context and relevance", e as propriedades são "added by GitHub staff after the query has been tested"; a página não dá limiares numéricos. — [CodeQL: query metadata style guide](https://github.com/github/codeql/blob/main/docs/query-metadata-style-guide.md)
- `@security-severity` é nota de 0,0 a 10,0 para consultas com `@tags security`; há "documented internal process" para gerar o valor, não descrito na página. — [CodeQL: query metadata style guide](https://github.com/github/codeql/blob/main/docs/query-metadata-style-guide.md)
- `@problem.severity`: error, warning, recommendation (consultas que não são de segurança); `@kind`: problem ou path-problem; `@tags`: correctness, maintainability, readability, security. — [CodeQL: metadata](https://codeql.github.com/docs/writing-codeql-queries/metadata-for-codeql-queries/)
- Suíte `default`: "highly precise and return few false positive code scanning results". — [GitHub: CodeQL query suites](https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-query-suites)
- `security-extended`: tudo do default mais consultas com "slightly lower precision and severity", podendo gerar mais falsos positivos. — [GitHub: CodeQL query suites](https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-query-suites)
- `security-and-quality`: tudo do extended mais consultas de manutenibilidade e confiabilidade; só no setup avançado. — [GitHub: CodeQL query suites](https://docs.github.com/en/code-security/concepts/code-scanning/codeql/codeql-query-suites)

### Inferences
- Política por camadas: gate duro só com regras de precisão alta (equivalente à suíte default); regras de menor precisão rodam como informativas. O Sentinel pode ter campo `precisao` por regra e níveis de suíte (bloqueante, estendida, qualidade).
- A precisão da CodeQL é atribuída após teste por equipe, não autodeclarada pelo autor da consulta; para o Sentinel, a precisão deveria vir de medição em corpus, não de declaração do autor da regra (inferência).

### Gaps
- Os limiares exatos de precisão/severidade que definem cada suíte (arquivos `.qls` / suite-helpers) não foram lidos: a página do GitHub em `misc/suite-helpers/README.md` falhou ao buscar. Não afirmo os limiares.
- Não há número publicado de taxa de falso positivo por nível de precisão nas fontes lidas.

## Juliet / NIST SARD e riscos de Goodhart / overfitting ao gabarito

### Takeaway
Juliet é conjunto sintético, com pares bad/good, manifest e rótulos com erros conhecidos; fontes lidas mostram que o gabarito tem casos errados e que a estrutura sintética favorece detecção por padrão. Não achei fonte que cite Goodhart pelo nome nem que meça overfitting de regra ao gabarito; isso fica como inferência.

### Cited Findings
- SARD é "a growing collection of test programs with documented weaknesses", em C, C++, Java, PHP e C#, mais de 150 classes de fraqueza e mais de 450.000 casos, mapeados a CWE. — [NIST SARD](https://samate.nist.gov/SARD/)
- A página do SARD lida não menciona Juliet nem limitações. — [NIST SARD](https://samate.nist.gov/SARD/)
- Juliet: "small, synthetic programs with deliberate bugs"; cada caso tem função "bad" com o bug e funções "good" equivalentes corrigidas. — [NIST IR 8304](https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8304.pdf)
- Rótulos vindos de comentários de código eram inconsistentes ("The hints are inconsistent"); Juliet 1.2 tinha erros sistemáticos antes desconhecidos e a 1.3 ainda tinha problemas. — [NIST IR 8304](https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8304.pdf)
- Funções "good" erradas: em CWE190, as good de 38 casos "are written wrong"; CWE191 também teve código ruim. — [NIST IR 8304](https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8304.pdf)
- A comparação inicial com o manifest "almost always produced thousands of mismatches"; o manifest tinha entradas fósseis e linhas erradas. — [NIST IR 8304](https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8304.pdf)
- Resultados dependem de quais classes e sítios são contados; avaliação por ferramenta "only reflects one aspect" de uso em produção. — [NIST IR 8304](https://nvlpubs.nist.gov/nistpubs/ir/2020/NIST.IR.8304.pdf)
- Caso SecureString (Juliet C#): o caso rotulado como falha grava só o nome do tipo, "There is no sensitive information unsafely written here"; a estrutura sintética "can favor tools optimized for pattern matching over those performing deeper semantic analysis". — [Sonar: Juliet C# SecureString](https://www.sonarsource.com/blog/juliet-c-benchmark-and-the-securestring-case/)
- A Sonar recusou implementar a detecção só para pontuar ("would only result in false positives") e removeu os casos CWE313/314/315/319 do gabarito e do cálculo de precisão; cita também casos CWE78 com premissa errada de `Process.start`. — [Sonar: Juliet C# SecureString](https://www.sonarsource.com/blog/juliet-c-benchmark-and-the-securestring-case/)
- Benchmarks Java usam código sintético diferente de aplicações reais; ferramentas por padrão podem pontuar bem e ter muitos falsos positivos em código real; no WebGoat, 11 de 28 lições são falsas ou de lógica de negócio; recomendação: testar em código representativo próprio medindo recall e precisão. A fonte é fornecedor de SAST (interesse comercial). — [Sonar: Java SAST benchmarks](https://www.sonarsource.com/blog/java-sast-benchmarks-why-you-shouldn-t-trust-them-blindly/)
- O autor excluiu cerca de 7% dos casos de lógica de negócio do gabarito, logo a pontuação depende de escolhas do fornecedor sobre o que conta como issue real. — [Sonar: Java SAST benchmarks](https://www.sonarsource.com/blog/java-sast-benchmarks-why-you-shouldn-t-trust-them-blindly/)

### Inferences
- Goodhart aplicado: se o Sentinel otimizar regras para o gabarito (ex.: casar nomes `bad`/`good` ou padrões do Juliet), a métrica sobe sem ganho real; o caso SecureString é a ilustração mais próxima nas fontes lidas, mas as fontes não usam o termo Goodhart.
- Mitigações plausíveis (não vindas de fonte): medir também em código real não visto, manter conjunto de validação separado do usado para escrever a regra, tratar divergência entre gabarito e regra como possível erro do gabarito (como a Sonar fez) e registrar a decisão.

### Gaps
- Nenhuma fonte lida cita "Goodhart" nem mede overfitting de regras ao Juliet; não busquei o paper IST 2015 (community.wvu.edu) nem o ROMEO (arXiv 2112.06623), que apareceram na busca e não foram abertos.
- Descrição oficial do Juliet (convenções de nomes, limitações) não lida na página do SARD; usei o NIST IR 8304 como fonte.
