# Gestão de fluxo de engenharia aplicada a muitos produtores de código (agentes) com um único aprovador humano

Nota de escopo: a pesquisa foi interrompida por limite de uso da ferramenta de busca (aprox. 10 chamadas feitas, as 6 últimas falharam). Só entra aqui o que foi lido em página buscada. Temas sem fonte lida estão em "Lacunas" de cada seção e não foram preenchidos de memória.

## 1. DORA/Accelerate: métricas, relatórios 2024/2025, lotes pequenos e retrabalho

### Takeaway
O DORA 2024 estimou que mais adoção de IA vinha com queda de estabilidade de entrega (-7,2%) e leve queda de vazão. O DORA 2025 viu vazão positiva com IA, mas a instabilidade continuou associada a IA. A explicação do relatório é que o volume de mudança sobe sem salvaguardas (testes, controle de versão, feedback rápido). Isso é diretamente o caso de um enxame que gera PRs mais rápido do que um humano aprova.

### Cited Findings
- DORA 2024: a adoção de IA veio acompanhada de queda estimada de 1,5% na vazão de entrega e de 7,2% na estabilidade de entrega (valores por aumento de 25% na adoção de IA, conforme o resumo do relatório 2025 citando a base de 2024). — [Google Cloud, anúncio DORA 2024](https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report); [PDF DORA 2025](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)
- DORA 2024: a cada 25% de aumento na adoção de IA, qualidade de documentação +7,5%, qualidade de código +3,4% e velocidade de revisão de código +3,1% (percepção); 39% dos respondentes relataram pouca ou nenhuma confiança em código gerado por IA. — [Google Cloud, anúncio DORA 2024](https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report)
- DORA 2024 apresenta "pequenos tamanhos de lote" apenas como prática básica necessária para entrega bem-sucedida, sem número específico. — [Google Cloud, anúncio DORA 2024](https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report)
- DORA 2025: ao contrário de 2024, a adoção de IA tem relação positiva com vazão de entrega e desempenho de produto, mas continua com relação negativa com estabilidade. — [Google Cloud, anúncio DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)
- DORA 2025: "Increased change volume without strong controls (automated testing, mature version control, fast feedback loops) leads to instability" (parafraseado pelo resumo do anúncio). Arquiteturas fracamente acopladas com feedback rápido ganham; sistemas fortemente acoplados com processos lentos têm pouco ou nenhum ganho. — [Google Cloud, anúncio DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)
- DORA 2025: "a IA amplifica o que já existe": times fortes melhoram, times com problemas têm os problemas intensificados. 90% usam IA no trabalho e mais de 80% acham que aumentou a produtividade; 30% têm pouca ou nenhuma confiança em código gerado por IA. — [Google Cloud, anúncio DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)
- DORA 2025 (PDF): "AI adoption now improves software delivery throughput" mas "it still increases delivery instability"; o relatório diz que a IA "não só não corrige a instabilidade, como está associada a mais instabilidade". — [PDF DORA 2025](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)
- DORA 2025 (PDF): "VSM" (mapeamento de fluxo de valor) atua como multiplicador de força para investimentos em IA; o relatório alerta que mais volume de mudança sem guardrails evoluídos pode elevar custos de verificação e coordenação; num exemplo hipotético de retrospectiva, "revisões demorando mais" é tratado com mudanças menores e mais fáceis de revisar (não é apresentado como achado formal). — [PDF DORA 2025](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)
- DORA 2025: pontos de partida recomendados a líderes incluem priorizar práticas fundamentais, fortalecer redes de segurança e investir na plataforma interna. — [Google Cloud, anúncio DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)
- O anúncio de 2024 se refere às "quatro métricas-chave do DORA, introduzidas em 2013". — [Google Cloud, anúncio DORA 2024](https://cloud.google.com/blog/products/devops-sre/announcing-the-2024-dora-report)

### Inferences
- O padrão DORA (vazão sobe, estabilidade não) prevê que um enxame sem portões automáticos fortes produz mais PRs mas mais retrabalho e mais falhas por mudança. O limitador a monitorar é estabilidade/retrabalho, não só contagem de PRs.
- Se a IA amplifica o sistema existente, o gargalo humano de aprovação será amplificado: aumentar produção de agentes sem aumentar a capacidade de verificação automática só aumenta a fila.
- Para o Sentinel, "lote pequeno" é o instrumento mais barato de controle: PRs pequenos reduzem custo de verificação por item e risco de reversão.

### Gaps
- Não consegui ler a página dora.dev/guides/dora-metrics (limite de uso). Portanto não tenho fonte lida para: lista das cinco métricas (frequência de implantação, lead time de mudanças, taxa de falha de mudança, tempo de recuperação e, a partir de 2024, taxa de retrabalho/rework rate), nem a divisão "vazão vs instabilidade". Isto está no conhecimento geral, mas precisa de verificação em dora.dev antes de ser citado.
- Não li o capítulo do "DORA AI Capabilities Model" (sete capacidades). O PDF tem 304 mil caracteres e só li os primeiros 100 mil. Não confirmei se "trabalhar em lotes pequenos" é uma das capacidades.
- Livro Accelerate/artigos de Forsgren não foram consultados.

## 2. Teoria das restrições, Kanban, WIP, lei de Little: fila de aprovação humana como gargalo

### Takeaway
O Kanban Guide define WIP, vazão, idade do item e tempo de ciclo como métricas de fluxo obrigatórias, exige controle explícito de WIP e política de pull (iniciar trabalho só com sinal claro de capacidade). Aplicado ao enxame: a capacidade de aprovação do João define o limite de WIP de "propostas aguardando veredito", e agentes só puxam novo trabalho quando essa fila cai abaixo do limite.

### Cited Findings
- WIP é "o número de itens de trabalho iniciados e não finalizados"; membros do sistema Kanban devem controlar explicitamente o número de itens entre os pontos de início e fim, mantendo o sistema nem acima nem abaixo do acordado; exceções ao controle de WIP devem constar na Definição de Fluxo. — [Kanban Guide](https://kanbanguides.org/english/)
- Quatro métricas de fluxo: vazão (itens finalizados por unidade de tempo, contagem exata), idade do item de trabalho (tempo desde o início até hoje), tempo de ciclo (início até fim) e WIP. O guia diz que são "sem sentido" se não informarem uma das três práticas do Kanban. — [Kanban Guide](https://kanbanguides.org/english/)
- Service Level Expectation (SLE): previsão de quanto tempo um item deve levar do início ao fim, com período e probabilidade (exemplo do guia: "85% dos itens serão finalizados em oito dias ou menos"), baseada no histórico de tempo de ciclo e visualizada na definição de fluxo. — [Kanban Guide](https://kanbanguides.org/english/)
- Pull: iniciar um item "somente quando há um sinal claro de que há capacidade"; WIP abaixo do limite sinaliza que novo trabalho pode ser selecionado. — [Kanban Guide](https://kanbanguides.org/english/)
- O Kanban Guide (página lida) não menciona a lei de Little. — [Kanban Guide](https://kanbanguides.org/english/)
- Google Engineering Practices: o máximo de tempo para responder a um pedido de revisão é um dia útil; o time otimiza a velocidade do time inteiro, não a de um desenvolvedor; revisões lentas atrasam funcionalidades e correções para todos e pressionam a aceitar código pior. "Most complaints about the code review process are actually resolved by making the process faster." — [Google eng-practices, velocidade da revisão](https://google.github.io/eng-practices/review/reviewer/speed.html)

### Inferences
- Aplicação do Kanban Guide ao enxame (inferência de aplicação): colunas "em trabalho pelos agentes" e "proposta aguardando João" devem ter limites de WIP separados; o limite da segunda deve refletir quantas propostas o João consegue julgar com qualidade no seu ritmo real (medir vazão de vereditos por semana).
- A SLE do aprovador (ex.: "85% das propostas julgadas em X dias") serve de contrato de serviço entre João e o enxame; a idade do item destaca propostas envelhecendo antes de virarem conflito de merge.
- A lei de Little (WIP = vazão x tempo de ciclo) permite estimar espera: com fila de N propostas e vazão de vereditos de V por semana, o tempo médio na fila é N/V. Fórmula conhecida, sem fonte lida nesta sessão; verificar antes de citar.
- Política de pull prática: o enxame não inicia novo L-NNN quando a coluna "aguardando João" está no limite; trabalho é reordenado em vez de acumulado.

### Gaps
- Não li fonte primária para Teoria das Restrições (Goldratt, cinco passos de focalização: identificar, explorar, subordinar, elevar, repetir) nem para a lei de Little. Não incluí conteúdo de memória.
- Não encontrei dados empíricos sobre limite de WIP ideal para fila de revisão com agentes de IA.

## 3. Revisão de código em escala: tamanho de PR, tempo de revisão, stacked PRs, merge queues, trunk-based, feature flags, dependências escondidas

### Takeaway
O guia do Google recomenda mudanças autocontidas e pequenas (cerca de 100 linhas razoável, 1000 geralmente grande) e resposta de revisão em até um dia útil. Para PRs paralelos de agentes, o resto do tema (merge queue, stacked, trunk-based, flags) ficou sem fonte lida.

### Cited Findings
- Tamanho certo de um CL é "uma mudança autocontida": a mudança mínima que trata de uma só coisa, geralmente uma parte de uma funcionalidade, incluindo o código de teste relacionado. — [Google eng-practices, CLs pequenos](https://google.github.io/eng-practices/review/developer/small-cls.html)
- Vantagens de CLs pequenos: revisados mais rápido e mais a fundo, menos probabilidade de introduzir bugs, menos trabalho perdido se rejeitados, mais fáceis de integrar, projetar e reverter, e bloqueiam menos o autor. — [Google eng-practices, CLs pequenos](https://google.github.io/eng-practices/review/developer/small-cls.html)
- "100 lines is usually a reasonable size for a CL, and 1000 lines is usually too large", mas o julgamento do revisor decide; número de arquivos importa (200 linhas em 1 arquivo pode ser aceitável, em 50 arquivos geralmente é grande); "when in doubt, write CLs that are smaller than you think you need"; remover um arquivo inteiro conta como cerca de uma linha; grandes mudanças de ferramenta de refatoração automática confiável podem ser aceitáveis. — [Google eng-practices, CLs pequenos](https://google.github.io/eng-practices/review/developer/small-cls.html)
- Para CLs grandes, o revisor deve pedir divisão; se impossível e sem tempo, comentar o design e devolver. Também é válido aprovar com comentários ("LGTM with comments") quando as pendências são pequenas ou opcionais. — [Google eng-practices, velocidade da revisão](https://google.github.io/eng-practices/review/reviewer/speed.html)
- Respostas individuais rápidas importam mais do que o tempo total da revisão; mesmo uma resposta curta dizendo quando você vai olhar ajuda. — [Google eng-practices, velocidade da revisão](https://google.github.io/eng-practices/review/reviewer/speed.html)
- A busca por "stacked PRs", merge queue e trunk-based retornou apenas títulos de páginas (por exemplo guia GitHub de merge queue, trunkbaseddevelopment.com), mas as páginas não foram lidas por causa do limite de uso.

### Inferences
- Sugestão de política (inferência a partir do guia do Google): limite de tamanho do patch do enxame na ordem de ~100 linhas por proposta como meta e ~1000 como teto duro, com exceção explícita para mudanças mecânicas; propostas acima do teto voltam ao agente para divisão.
- Para o Sentinel, a regra "um L-NNN = uma mudança autocontida com testes" já é compatível com a orientação do Google. A subida de PR em rascunho e o veredito da CI funcionam como o portão automático antes da atenção humana.

### Gaps
- Sem fonte lida para: documentação de merge queue do GitHub, trunk-based development (duração de branches, feature flags), stacked PRs, estudos empíricos de revisão (Microsoft, Cisco/SmartBear, Google "Modern Code Review") e técnicas para evitar conflito/dependência escondida entre PRs paralelos (ex.: declarar arquivos tocados por item, serializar itens que tocam o mesmo módulo). Todas as seis buscas finais falharam por limite de uso.

## 4. Planejamento: critérios de aceite verificáveis, priorização (WSJF/RICE), dependências e caminho crítico

### Takeaway
Não pesquisei este tema; nenhuma fonte foi buscada ou lida.

### Cited Findings
- Nenhum achado com fonte. A única conexão encontrada é indireta: o DORA 2025 diz que VSM multiplica o valor de investimentos em IA e que "priorizar práticas fundamentais" é ponto de partida de líderes. — [PDF DORA 2025](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf); [Google Cloud, anúncio DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report)

### Inferences
- Para ordenar lacunas técnicas por custo do atraso dividido por tamanho (WSJF) ou alcance x impacto x confiança / esforço (RICE) seria preciso confirmar definições em fonte primária (SAFe, Intercom). Não fiz.

### Gaps
- Todo o tema: critérios de aceite verificáveis (Given/When/Then, testes executáveis), WSJF, RICE, gestão de dependências, caminho crítico. Requer nova rodada de pesquisa.

## 5. Medição do próprio enxame: indicadores e como evitar métricas de vaidade

### Takeaway
As métricas de fluxo do Kanban Guide (vazão, tempo de ciclo, idade do item, WIP) e o par vazão/instabilidade do DORA fornecem a base. O Kanban Guide adverte que métricas sem uso em decisões são "sem sentido", o que é o critério anti-vaidade mais bem sustentado nesta pesquisa.

### Cited Findings
- As métricas de fluxo são "meaningless unless they can inform one or more of the three Kanban practices" (quer dizer: só valem se alimentarem decisões sobre o fluxo). — [Kanban Guide](https://kanbanguides.org/english/)
- DORA 2024/2025: vazão e estabilidade devem ser lidas juntas, porque mais IA elevou vazão (2025) sem corrigir instabilidade. — [PDF DORA 2025](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)
- DORA 2025: 30% dos respondentes não confiam em código gerado por IA e o relatório aponta aumento de custos de verificação com mais volume de mudança. — [Google Cloud, anúncio DORA 2025](https://cloud.google.com/blog/products/ai-machine-learning/announcing-the-2025-dora-report); [PDF DORA 2025](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)

### Inferences
- Indicadores propostos para o enxame (inferência a partir das fontes acima; os nomes são da aplicação, não das fontes): vazão de propostas aprovadas por semana; tempo de ciclo L-NNN (início até veredito); idade das propostas aguardando o João; WIP na fila de aprovação; taxa de rejeição/retrabalho por proposta; taxa de CI vermelha por código gerado (equivale à taxa de falha de mudança do DORA, medida no PR em rascunho).
- Contagem de PRs abertos ou linhas geradas é vaidade: sobe com a produção e não diz nada sobre valor entregue ou fila. Medir apenas o que é aprovado e permanece sem reversão.
- Cuidado com a lei de Goodhart (conhecimento geral, sem fonte lida): se o agente for avaliado por aprovação, tende a produzir patches triviais; combinar vazão com rejeição e reversão.

### Gaps
- Sem fonte lida sobre métricas de vaidade, lei de Goodhart, SPACE framework, ou métricas específicas para agentes de IA.
- Dados empíricos de taxa de CI vermelha em código gerado por agentes não foram encontrados.
