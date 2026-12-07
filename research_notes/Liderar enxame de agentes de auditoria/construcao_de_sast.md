# Construir e evoluir uma ferramenta de auditoria de software (SAST/qualidade/arquitetura) com qualidade de mercado

Nota de cobertura: a pesquisa foi interrompida por limite de uso da conta (5 horas) depois de ~20 chamadas. Os blocos sobre Google, Meta, Coverity, Johnson et al., OWASP Benchmark e LLM para triagem têm fonte lida. Os blocos sobre Semgrep, SonarQube, CodeQL/SARIF, Snyk Code, Checkmarx, Juliet/SARD e roadmap de maturidade NÃO foram lidos (as buscas só devolveram listas de links ou o fetch falhou) e estão em "Gaps". Nada foi preenchido de memória.

## 1. Falso positivo como causa de abandono: o que dizem os estudos e que regras saem deles

### Takeaway
Os quatro trabalhos clássicos convergem: falso positivo (FP) e má apresentação do aviso matam a adoção, e o momento da entrega pesa tanto quanto a precisão. Os números citáveis são: Google exige 0% de FP efetivo em checagem de compilação e até 10% em code review; a Meta viu a taxa de correção ir de quase zero (relatório em lote) para mais de 70% (comentário no diff) com o mesmo FP; a Coverity diz que acima de 30% de FP os problemas começam e mira abaixo de 20% nos checkers estáveis.

### Cited Findings
- Johnson et al. (ICSE 2013) entrevistaram 20 desenvolvedores; todos acharam as ferramentas benéficas, e as barreiras incluem falsos positivos e a forma como os avisos são apresentados, entre outras. Os autores sugerem um mecanismo interativo para ajudar a corrigir o defeito. — [Google Research, resumo do paper](https://research.google/pubs/why-dont-software-developers-use-static-analysis-tools-to-find-bugs/) (só o resumo foi lido; o PDF do GMU não abriu)
- Google define "falso positivo efetivo" como o problema em que o desenvolvedor não tomou nenhuma ação positiva depois de ver o aviso; quem decide a taxa percebida é o desenvolvedor, não o autor da ferramenta. Se o aviso estava errado mas o desenvolvedor corrigiu mesmo assim por legibilidade, não conta como FP. — [CACM 2018, "Lessons from Building Static Analysis Tools at Google"](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google: checagens em tempo de compilação devem ter zero FP efetivo; checagens em code review podem ter até 10% de FP efetivo; as checagens devem ser compreensíveis, acionáveis (com correção mecânica quando possível) e focadas em correção, não em estilo. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google, botão "Not useful": abre bug contra a equipe dona do analisador; se a razão "Not useful" / "Please fix" passa de 10%, o analisador é desligado até os autores melhorarem. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google: configuração só por projeto, nunca por usuário, para todos que mexem no projeto verem o mesmo resultado; a personalização por usuário no FindBugs gerou visões inconsistentes e queda de uso. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google, momento do achado: numa pesquisa, 74% dos problemas pegos em compilação foram considerados "problemas reais", contra 21% dos achados em código já commitado; 6% dos de compilação foram críticos contra 0% dos de código commitado. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google, FindBugs Fixit (2009): de 9.473 avisos, 3.954 foram revisados, 640 corrigidos e 1.746 viraram relatórios de bug. Isto sugere que revisão em massa de backlog rende pouco por aviso. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google, correção sugerida: na pesquisa do Error Prone, 57% dos desenvolvedores ficaram felizes em receber a correção proposta, 41% neutros e 2% negativos. Em janeiro de 2018 o Tricorder analisava cerca de 50 mil mudanças por dia, com mais de 5 mil cliques em "Please fix" e cerca de 3 mil correções automáticas aplicadas por dia; 146 analisadores, 125 contribuídos de fora da equipe. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Meta: a primeira implantação foi em lote, com taxa de correção "perto de zero" (20-30 problemas atribuídos, quase nenhum agido). Mudada para rodar no diff, a taxa de correção "disparou para mais de 70%" com a mesma análise e a mesma taxa de FP. — [Distefano et al., "Scaling Static Analyses at Facebook" (cópia UCL)](https://discovery.ucl.ac.uk/10084236/1/O%27Hearn%20AAM%20scaling-static-analysis-at-facebook.pdf)
- Meta: meta de FP "menos de 20%"; a tolerância a FP é maior para segurança do que para falhas de crash/performance; a análise do Infer visa rodar em 15-20 min por diff; o Zoncolan analisa 100 milhões de linhas de Hack em menos de 30 min num servidor de 24 núcleos; mais de 100 mil problemas sinalizados pelo Infer foram resolvidos; taxa de ação do Zoncolan acima de 80%. — [Distefano et al., Meta (cópia UCL)](https://discovery.ucl.ac.uk/10084236/1/O%27Hearn%20AAM%20scaling-static-analysis-at-facebook.pdf)
- Meta: mais de 50% das correções de null deref, data race e segurança eram de bugs com traço interprocedural; a taxa de correção da análise de concorrência (RacerD) era cerca de 50% até março de 2018. — [Distefano et al., Meta (cópia UCL)](https://discovery.ucl.ac.uk/10084236/1/O%27Hearn%20AAM%20scaling-static-analysis-at-facebook.pdf)
- Coverity (Bessey et al.): "In our experience, more than 30% easily cause problems"; miram abaixo de 20% para checkers "estáveis". — [CACM, "A few billion lines of code later"](https://cacm.acm.org/research/a-few-billion-lines-of-code-later)
- Coverity: "People ignore the tool. True bugs get lost in the false", e um ciclo vicioso em que baixa confiança leva a rotular bugs complexos como FP, reduzindo ainda mais a confiança. — [CACM, Coverity](https://cacm.acm.org/research/a-few-billion-lines-of-code-later)
- Coverity: os primeiros relatórios importam desproporcionalmente ("if the first N reports are false positives (N = 3?)..."); explicação mal entendida faz o erro ser ignorado ou virar FP; "Explaining errors is often more difficult than finding them". — [CACM, Coverity](https://cacm.acm.org/research/a-few-billion-lines-of-code-later)
- Coverity: rótulos de triagem ficam num banco e são reaplicados em execuções futuras (mecanismo de baseline/supressão persistente); heurística conservadora: código que não é tocado há anos, não modificar. — [CACM, Coverity](https://cacm.acm.org/research/a-few-billion-lines-of-code-later)

### Inferences
- Regras operacionais para o Sentinel que decorrem dos números: (a) medir FP "efetivo" (ação do desenvolvedor), não só FP técnico; (b) tetos por classe: regra bloqueante (gate) com FP efetivo próximo de 0, regra de aviso até 10-20%, acima de 30% rebaixar ou desligar; (c) mecanismo "Não útil" por regra com auto-desativação quando a razão passar de ~10%; (d) entregar no diff/PR e não como relatório de repositório inteiro; (e) triagem persistente (baseline com fingerprint); (f) mensagem com traço/explicação e, se possível, correção sugerida.
- Os três limites (Google 10%, Meta 20%, Coverity 20-30%) são práticas de empresas, não leis; foram medidos em contextos muito diferentes (Google mede ação, Coverity mede julgamento do usuário). Não misturar as métricas.
- "Só código novo" é inferência a partir do efeito do momento da entrega (74% vs 21% no Google; 70% vs ~0 na Meta), mas nenhuma das fontes lidas usa exatamente essa expressão; o conceito formal de "new code" aparece na documentação do SonarQube (não lida, ver Gaps).

### Gaps
- Texto completo de Johnson et al. 2013 (PDF do GMU retornou página errada): faltam número de entrevistados por categoria e citações; só há o resumo.
- Não foi verificado o "Tricorder: Building a Program Analysis Ecosystem" (ICSE 2015) nem o capítulo 20 do livro "Software Engineering at Google" (apareceram na busca, não foram abertos).
- Um arXiv de 2026 apareceu na busca ("On Improving the Adoption, Usability, and Retention of SAST Tools", arxiv.org/pdf/2611.21621) mas não foi aberto; pode trazer dados recentes sobre retenção.

## 2. Como Semgrep, CodeQL, SonarQube, Snyk Code e Checkmarx desenham regras, taint, quality gate, SARIF, fingerprints, "new code"

### Takeaway
Não consegui ler a documentação destes produtos por limite de uso; esta seção está essencialmente vazia por falta de fonte lida. As buscas indicam que existem as páginas oficiais certas para o próximo pesquisador abrir (listadas abaixo).

### Cited Findings
- A busca por regras do Semgrep devolveu as páginas oficiais "Testing rules" e "Contribute rules to the Semgrep Registry" (documentação oficial, conteúdo não lido): [Testing rules](https://semgrep.dev/docs/writing-rules/testing-rules), [Contributing rules](https://docs.semgrep.dev/contributing/contributing-to-semgrep-rules-repository) (o segundo respondeu com redirecionamento 302 e o fetch seguinte falhou por limite de uso).
- Para o OWASP Benchmark, a página do projeto diz que é um conjunto de testes Java e Python, aplicação web executável e open source; a intenção declarada é que todas as vulnerabilidades deliberadamente incluídas e pontuadas sejam realmente exploráveis, "a fair test"; geradores de scorecard para várias ferramentas ficam no projeto BenchmarkUtils; versão mais recente v1.2, licença GPL v2.0. — [OWASP Benchmark](https://owasp.org/www-project-benchmark/)

### Inferences
- Nenhuma que se sustente em fonte lida. Observação de planejamento: as práticas descritas no brief (teste por regra com casos positivo/negativo, metadados de severidade/confiança/CWE, fingerprints parciais em SARIF, quality gate sobre código novo) são plausíveis como padrão de mercado, mas precisam ser confirmadas nas páginas acima antes de entrar no relatório como fato.

### Gaps
- Semgrep: anotações de teste (`ruleid:`/`ok:`), campos de metadata (confidence, likelihood, impact, CWE, OWASP), taint mode e requisitos do registry: não lidos.
- CodeQL: `@precision`, `@security-severity`, `@tags` com CWE, qualidade de consulta, testes `.expected`: não lidos.
- SonarQube: quality gate "Sonar way", "Clean as You Code", new code period: o fetch de docs.sonarsource.com falhou por limite de uso.
- SARIF 2.1.0 (OASIS) e `partialFingerprints`/`primaryLocationLineHash` e como o GitHub deduplica alertas: o fetch da documentação do GitHub falhou por limite de uso; a especificação OASIS não foi aberta.
- Snyk Code e Checkmarx: nenhuma busca foi feita.

## 3. Medir precisão e recall com honestidade (OWASP Benchmark, Juliet/SARD, overfitting, Goodhart, calibração em repositórios reais)

### Takeaway
Benchmarks sintéticos são úteis como teste de regressão e de fumaça, mas a evidência lida aponta que o desempenho neles não generaliza para código real; a calibração de verdade exige rotular alertas em repositórios reais. A parte de Goodhart/overfitting do gabarito está apoiada apenas em fontes indiretas (um blog de fornecedor e um paper de LLM); não há fonte lida específica sobre "regra que decora o benchmark".

### Cited Findings
- O OWASP Benchmark é um conjunto executável e open source em Java e Python, em que todas as vulnerabilidades pontuadas são exploráveis; scorecards para ferramentas são gerados pelo BenchmarkUtils. — [OWASP Benchmark](https://owasp.org/www-project-benchmark/)
- Um post de fornecedor (ShiftLeft) descreve o Benchmark v1.2 como "exemplos sintetizados de vulnerabilidades bastante simplistas", "não é uma medida perfeita, mas uma janela" para a capacidade da ferramenta, diz que taxas separadas de verdadeiro e falso positivo importam mais do que o índice de Youden, que os resultados de fornecedores são "muitas vezes difíceis de replicar" e que "nothing beats running a tool against a real-life application". Fonte de fornecedor com interesse; usar com cautela. — [ShiftLeft, "Beating the OWASP Benchmark"](https://dev.to/shiftleft/beating-the-owasp-benchmark-2lop)
- Em um estudo de filtragem de FP com agentes LLM, a união dos alertas de quatro ferramentas SAST no OWASP Benchmark v1.2 (2.740 casos) tinha FP inicial de 98,3%; o melhor agente (SWE-agent com Claude Sonnet 4) baixou o FP residual para 6,3%, mas a melhor configuração rotulou 314 de 1.415 vulnerabilidades reais como FP (retenção de 77,7%), com perdas pequenas em injeção (1,10% em CWE-89) e graves em criptografia/política (77,17% em CWE-327, 84,50% em CWE-328, 50% em CWE-614). — [Sifting the Noise, arXiv 2601.22952](https://arxiv.org/html/2601.22952v1)
- Num estudo (ZeroFalse), os modelos foram fortes no OWASP Java Benchmark (F1 0,912 grok-4, 0,910 gemini-2.5-pro) mas gemini-2.5-pro caiu de ~0,91 para 0,37 num conjunto real pequeno (OpenVuln, 58 alertas); os autores dizem que modelos "podem sofrer overfitting a padrões de benchmark que não existem no mundo real" e notam que benchmarks têm artefatos (comentários, nomes de variáveis descritivos) ausentes em código de produção; conjunto real é pequeno, o que limita a generalização. — [ZeroFalse, arXiv 2510.02534](https://arxiv.org/html/2510.02534v1)
- O estudo de agentes acima foi feito só em Java, com avaliação real de 50 alertas rotulados por um único anotador, o que limita as conclusões. — [Sifting the Noise, arXiv 2601.22952](https://arxiv.org/html/2601.22952v1)

### Inferences
- Se um benchmark sintético tem rótulos conhecidos e a equipe ajusta regras até a nota subir, a nota deixa de medir qualidade (Goodhart). As evidências acima mostram a versão do problema em LLMs (queda de 0,91 para 0,37) mas isto é um análogo, não uma prova para regras determinísticas.
- Prática recomendada derivada: (1) manter um conjunto de ajuste e um conjunto de validação separado, congelado e rotulado por alguém que não escreveu as regras; (2) reportar TPR e FPR por CWE e não só um índice agregado; (3) incluir alertas rotulados de repositórios reais (a amostra de 50-58 alertas dos estudos é pequena demais; usar mais e com dois anotadores); (4) tratar a nota no Benchmark como teste de regressão, não como meta.
- Para Java/Quarkus, TypeScript/Angular/React, Docker/K8s e SQL, o OWASP Benchmark cobre só Java e Python, logo não ajuda em TS/Angular/IaC/SQL; seria preciso construir corpus próprio.

### Gaps
- Juliet/NIST SARD: nenhuma fonte lida (nem existência, escopo, tamanho de casos, ou críticas).
- A definição formal do Youden no Benchmark (TPR menos FPR) não foi confirmada na página (ela só aponta para a Wikipedia); a fórmula é conhecimento geral, não foi citada de fonte lida.
- Sem fonte específica sobre Goodhart/overfitting de regra ao gabarito em SAST determinístico.
- Sem fonte sobre protocolos de calibração em repositórios reais (amostragem, concordância entre anotadores).

## 4. Pesquisa 2024-2026 sobre LLMs/agentes em análise estática

### Takeaway
LLMs reduzem muito FP em benchmarks sintéticos (até ~92% de redução no OWASP), mas perdem verdadeiros positivos de forma desigual por CWE, generalizam mal para código real e, segundo os autores, não devem suprimir alertas automaticamente; devem apoiar a decisão humana.

### Cited Findings
- Sifting the Noise (arXiv 2601.22952, jan/2026): agentes Aider, OpenHands e SWE-agent com Claude Sonnet 4, DeepSeek Chat e GPT-5 contra uma base zero-shot. Melhor: SWE-agent + Claude Sonnet 4 com FP residual de 6,3% (redução de 92,1%), contra 23,0% do Claude puro; para DeepSeek Chat o modelo puro (11,2%) superou as variantes agênticas. Em alertas CodeQL de Vul4J, até 93,3% de identificação de FP (GPT-5 com OpenHands), em amostra de 50 alertas (31 FP, 19 TP). Custo médio por tarefa de ~US$ 0,05 a ~US$ 0,19 (Claude Sonnet 4), ~US$ 0,03 a US$ 0,11 (GPT-5), US$ 0,0028 (DeepSeek com Aider). Os autores concluem que agentes não devem fazer supressão automática incondicional e recomendam uso como apoio à decisão, em especial em categorias de alto risco como criptografia. — [arXiv 2601.22952](https://arxiv.org/html/2601.22952v1)
- ZeroFalse (arXiv 2510.02534, out/2025): usa saída de analisador estático (traço fonte-sink anotado) mais micro-rubrica por CWE e checklist no prompt; no OWASP Java Benchmark usou 1.974 casos que acionaram alerta do CodeQL (525 FP, 1.449 vulneráveis); F1 de 0,912 (grok-4) e 0,910 (gemini-2.5-pro) no OWASP, e no OpenVuln (58 alertas de 7 projetos reais com GHSA) gpt-5 obteve F1 0,955. Alguns modelos pioraram com o prompt otimizado (deepseek-r1 no OWASP 0,895 para 0,791; gemini no OpenVuln 0,615 para 0,372). O ablation não isola o efeito do conteúdo CWE-específico dos outros acréscimos. O resumo diz recall e precisão acima de 90%, mas o recall do grok-4 no OpenVuln no corpo é 0,857 (resumo exagera). Autores listam como problemas abertos: definir "contexto suficiente", intenção do desenvolvedor e sanitizadores customizados. — [arXiv 2510.02534](https://arxiv.org/html/2510.02534v1)
- Apareceram na busca (títulos, conteúdo não lido): "Reducing False Positives in Static Bug Detection with LLMs" ([arXiv 2601.18844](https://arxiv.org/html/2601.18844v1)), um artigo de 2024 em arXiv 2411.03079 e "LLM-Driven SAST-Genius" ([arXiv 2509.15433](https://arxiv.org/pdf/2509.15433)); InferFix (Meta/Microsoft, reparo com LLM guiado pelo Infer; [arXiv 2303.07263](https://arxiv.org/pdf/2303.07263)). Nenhum foi lido; não usar números deles.

### Inferences
- Para o Sentinel: usar LLM como segundo estágio de triagem sobre achados de regras determinísticas (com traço fonte-sink no prompt), registrar a decisão como "sugestão" com rationale, e nunca suprimir automaticamente; manter humano (o João) com a decisão final, o que já é a regra do enxame.
- Medir sempre retenção de verdadeiros positivos por CWE antes de ligar qualquer filtro LLM, porque a perda concentra-se em criptografia/política (77-85%) e é baixa em injeção.
- Resultados de ~0,91-0,95 de F1 são em conjuntos pequenos ou sintéticos; não extrapolar para Quarkus/Angular reais sem validar internamente.
- Geração de regras por LLM e riscos (prompt injection no código auditado, contaminação de benchmark, não determinismo) não foram cobertos por fonte lida; o único risco de não determinismo vem do aviso dos autores (temperatura zero ainda não é totalmente determinística).

### Gaps
- Geração de regras (Semgrep/CodeQL) por LLM: sem fonte lida.
- Prompt injection / segurança de agentes de auditoria: sem fonte lida.
- Vários papers 2024-2026 só vistos por título (acima).
- Contaminação de dados de treino com o OWASP Benchmark: o ZeroFalse não discute.

## 5. Roadmap de maturidade de uma ferramenta SAST e maior retorno por esforço

### Takeaway
Não há fonte lida que descreva um modelo de maturidade de SAST. O que se pode afirmar com fonte é o que as empresas aprenderam: onde e quando entregar o achado pesa mais do que adicionar mais regras.

### Cited Findings
- Mesma análise, mesma taxa de FP: entregar no diff elevou a taxa de correção de quase zero para mais de 70% na Meta. — [Distefano et al., Meta (cópia UCL)](https://discovery.ucl.ac.uk/10084236/1/O%27Hearn%20AAM%20scaling-static-analysis-at-facebook.pdf)
- Google: achados em compilação foram "problemas reais" em 74% dos casos contra 21% em código já commitado. — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Google: botão de feedback com desativação automática de analisador acima de 10%, correções sugeridas aplicáveis com um clique e contribuição de regras por muitas pessoas (125 de 146 analisadores vieram de fora da equipe). — [CACM 2018, Google](https://cacm.acm.org/magazines/2018/4/226371-lessons-from-building-static-analysis-tools-at-google/pdf)
- Coverity: triagem persistente reaplicada entre execuções; os primeiros relatórios são decisivos para a confiança. — [CACM, Coverity](https://cacm.acm.org/research/a-few-billion-lines-of-code-later)

### Inferences
- Ordem de investimento por retorno esperado, derivada apenas das fontes acima (não de um modelo de mercado citado): (1) precisão e explicação das regras existentes antes de aumentar cobertura; (2) entrega no PR/diff e só em código alterado; (3) baseline/triagem persistente com fingerprint estável; (4) canal de feedback por regra com métrica de FP efetivo e desativação automática; (5) correções sugeridas; (6) análise interprocedural/taint (a Meta viu mais de 50% das correções vindas de bugs com traço interprocedural); (7) só depois, triagem com LLM com retenção de TP medida.
- Isto é uma priorização minha; trate como hipótese.

### Gaps
- Nenhum modelo de maturidade de SAST (ex.: OWASP SAMM, BSIMM) foi lido.
- Custo/esforço relativo de cada etapa: sem dados.
