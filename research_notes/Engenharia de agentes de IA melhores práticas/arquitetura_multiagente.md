# Arquitetura multiagente para agentes LLM (orquestrador, workers com área própria, verificador cego)

Estado: pesquisa de 2026-12-07. Fontes lidas via WebFetch (cópias em cache; datas de recuperação variam). Onde só vi título de resultado de busca, não uso como evidência.

## 1. Anthropic: sistema de pesquisa multiagente e orientação de subagentes

### Takeaway
Padrão orquestrador-worker da Anthropic rendeu ganho grande em pesquisa (paralelizável, leitura), ao custo de cerca de 15x tokens; a própria Anthropic diz que a maioria das tarefas de código é pior candidata, por ter menos partes paralelizáveis e mais dependências. A brief de delegação (objetivo, formato, ferramentas, limites) e a escala de esforço no prompt são as regras mais acionáveis.

### Cited Findings
- Lead (Opus 4) planeja e cria subagentes (Sonnet 4) que buscam em paralelo; um CitationAgent separado anexa fontes; o multiagente superou o Opus 4 sozinho em 90,2% na avaliação interna de pesquisa — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- O lead grava o plano em memória externa porque o contexto é truncado acima de 200k tokens — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Escala de esforço embutida no prompt: fato simples = 1 agente com 3-10 chamadas; comparação direta = 2-4 subagentes com 10-15 chamadas cada; pesquisa complexa = mais de 10 subagentes com responsabilidades divididas — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Brief de delegação: objetivo, formato de saída, orientação de ferramentas/fontes e limites claros da tarefa. Briefs vagos geraram trabalho duplicado (um subagente na crise de chips de 2021, outros dois na cadeia de suprimentos de 2025) — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Paralelismo: lead sobe 3-5 subagentes de uma vez e cada um usa 3+ ferramentas em paralelo; redução de até 90% no tempo em consultas complexas — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Custo: agentes usam ~4x tokens de chat; multiagente ~15x. Uso de tokens explicou 80% da variância no BrowseComp (95% com chamadas de ferramenta e escolha de modelo) — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Falhas iniciais: 50 subagentes para consulta simples, busca infinita por fontes inexistentes, excesso de mensagens entre agentes — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Maus encaixes declarados: tarefas em que todos os agentes precisam do mesmo contexto ou com muitas dependências; a maioria das tarefas de código; coordenação/delegação em tempo real — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Avaliação: começar com ~20 consultas representativas; um juiz LLM com rubrica (precisão factual, citações, completude, qualidade de fontes, eficiência) deu 0,0-1,0 e pass/fail; julgar estado final, não o caminho — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Estado e erros: retomar de onde parou em vez de reiniciar; combinar retry, checkpoints e deixar o agente se adaptar a falha de ferramenta; rainbow deployments porque agentes ficam no meio de execução — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Gargalo conhecido: o lead espera cada lote de subagentes (síncrono), o que impede direcionamento; assíncrono planejado mas complica coordenação de resultados e erros — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Um agente testador de ferramentas que reescreveu descrições reduziu 40% o tempo de conclusão — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)
- Claude Code (docs): subagente roda em contexto próprio, não vê o histórico da conversa e devolve só um resumo; indicado quando a tarefa lateral encheria a conversa com saída que não será reaproveitada. Delegação é guiada pelo campo `description`; padrão de pelo menos 20 subagentes simultâneos; aninhamento até 3 níveis (configurável, 1 desliga); `isolation: worktree` dá cópia git isolada; `tools`/`disallowedTools` restringem ferramentas — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)
- Workflows de "Building effective agents": encadeamento, roteamento, paralelização (sectioning e voting), orquestrador-workers (para mudanças em número imprevisível de arquivos), avaliador-otimizador; recomenda a solução mais simples e alerta que frameworks escondem prompts — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)

### Inferences
- Para o Sentinel (código, não pesquisa), a própria Anthropic prevê ganho menor: só vale paralelizar áreas realmente independentes, com brief fechado e propriedade de arquivos explícita.
- Efeito 80% de tokens sugere que parte do ganho multiagente é orçamento de computação, não "inteligência de equipe"; comparar sempre com baseline de mesmo orçamento.

### Gaps
- Não achei, nesta rodada, guia oficial da Anthropic específico para multiagente de escrita de código com números; a página de docs lida foi truncada (agent teams não cobertos).

## 2. Cognition: "Don't build multi-agents" e continuações

### Takeaway
Causa real das falhas: decisões implícitas conflitantes em ações paralelas sem contexto compartilhado. Em abril de 2026 a Cognition recuou para "multiagente funciona quando a escrita continua single-threaded e os agentes extras contribuem inteligência, não ações".

### Cited Findings
- Dois princípios: compartilhar contexto (traços completos, não só mensagens) e lembrar que ações carregam decisões implícitas; arquiteturas que violam isso devem ser descartadas — [Cognition, Don't Build Multi-Agents](https://cognition.com/blog/dont-build-multi-agents)
- Exemplo do clone de Flappy Bird: um subagente fez fundo estilo Mario, outro um pássaro incompatível; o agente final teve de reconciliar — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Recomendação: agente linear de thread única; para tarefas longas, um modelo à parte comprime histórico em decisões-chave (descrito como difícil de acertar) — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Em jun/2025, subagentes do Claude Code não rodavam em paralelo com o principal e respondiam perguntas estreitas em vez de escrever código — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- "Multi-Agents: What's Actually Working" (Walden Yan, 2026-04-22): funcionam subagentes só-leitura (parecem chamadas de ferramenta), loop de revisão código-revisor com contexto limpo vendo só o diff, "Smart Friend" (modelo pequeno escala decisões difíceis a um maior com fork do contexto completo), roteamento entre modelos de fronteira e gerente/filhos coordenados por MCP interno ("map-reduce-and-manage") — [Cognition, What's Actually Working](https://cognition.com/blog/multi-agents-working)
- Causas de falha: escritores paralelos fazem escolhas implícitas conflitantes (estilo, casos de borda); "context rot"; gerente treinado em tarefas pequenas fica prescritivo demais; agentes supõem estado compartilhado com os filhos, mas mensagens entre agentes não acontecem por padrão; loops de revisão podem ciclar muitas rodadas — [Cognition](https://cognition.com/blog/multi-agents-working)
- Números: Devin Review acha em média 2 bugs por PR, ~58% graves; uso de Devin no maior segmento empresarial cresceu ~8x em 6 meses (dado do fornecedor) — [Cognition](https://cognition.com/blog/multi-agents-working)
- Contrapontos empíricos: CAID (manager + engenheiros em git worktrees isolados, merge só após testes) ganhou sobre agente único: PaperBench 57,2 para 63,3 (Sonnet 4.5), Commit0-Lite 53,1 para 59,1; compartilhar workspace com restrições só por instrução ("soft isolation") ficou em 55,5, abaixo do agente único; 4 engenheiros superaram 2, mas 8 pioraram; custo maior e pouca economia de tempo porque integração é sequencial — [arXiv 2603.21489](https://arxiv.org/html/2603.21489v1)
- No CAID, delegar o arquivo crítico (autodiff.py no minitorch) subiu o pass rate de 8,7% para 34,3% — [arXiv 2603.21489](https://arxiv.org/html/2603.21489v1)
- ParallACT (155 tarefas de 2 agentes em repo compartilhado): sucesso em tarefas contraditórias cai de 62% (oráculo) para 16% com agentes paralelos sem ciência um do outro; complementares de 86% para 57%; avisar que existe um par só leva a 26% (não significativo); handoff sequencial A→B leva a 54%; em 58% das falhas paralelas contraditórias cada patch passa sozinho e a combinação falha; só 21-23% das mensagens são lidas antes da primeira edição do destinatário — [arXiv 2611.00314](https://arxiv.org/pdf/2611.00314)

### Inferences
- Mitigações convergentes: um único escritor por área/arquivo, contexto compartilhado por fork ou briefing completo, subtarefas estreitas, integração sequencial e testada, revisor/verificador de contexto limpo.
- Para workers paralelos do Sentinel: isolar por worktree e por propriedade de arquivos; conflitos semânticos (patches que passam sozinhos) só aparecem na integração, então o orquestrador precisa de um portão de integração.

### Gaps
- A página lida do post original não cita número; "Devin Fusion/Devin bots" apareceram apenas como títulos de busca e não foram lidos, portanto sem evidência aqui.
- ParallACT é diagnóstico (2 agentes), não mede frequência real de conflito.

## 3. Pesquisa sobre falha multiagente: MAST, escala de sistemas, números

### Takeaway
Falhas vêm mais de especificação, desalinhamento e verificação fraca do que do modelo; topologia errada pode custar até -70% e agentes independentes sem verificação central amplificam erro ~17x contra ~4x com coordenação centralizada.

### Cited Findings
- MAST: 14 modos de falha em 3 categorias, 1600+ traços anotados em 7 frameworks; taxonomia feita de 150 traços com kappa 0,88 — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- Prevalência (traços do paper): design de sistema 44,2% (desobedecer especificação de tarefa 11,8%; repetição de passos 15,7%; ignorar condição de término 12,4%); desalinhamento entre agentes 32,3% (descompasso raciocínio-ação 13,2%; desvio de tarefa 7,4%; não pedir esclarecimento 6,8%); verificação de tarefa 23,5% (término prematuro 6,2%; verificação ausente/incompleta 8,2%; incorreta 9,1%) — [arXiv 2503.13657 (PDF)](https://arxiv.org/pdf/2503.13657)
- Intervenções: ChatDev ProgramDev 25,0 para 34,4 com prompt melhor e para 40,6 com nova topologia; AG2 GPT-4 +5,0 por prompt e +0,75 por topologia; conclusão dos autores: correções táticas rendem pouco, falhas pedem redesenho estrutural (verificação, protocolos, memória/estado) — [arXiv 2503.13657 (PDF)](https://arxiv.org/pdf/2503.13657)
- Verificadores existentes costumam fazer checagem superficial (ex.: só compila); recomendam verificação multinível — [arXiv 2503.13657 (PDF)](https://arxiv.org/pdf/2503.13657)
- Escala de agentes (Google/MIT): 180 configurações, 5 arquiteturas, 4 benchmarks, 3 famílias de modelo (post do blog); multiagente centralizado +80,9% em Finance-Agent (paralelizável); toda variante multiagente degradou 39-70% em PlanCraft (sequencial); erro amplificado 17,2x em sistemas independentes contra 4,4x em centralizados; modelo preditivo acerta a melhor arquitetura em 87% das configurações não vistas — [Google Research blog](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/)
- Versão do abstract no arXiv: 260 configurações, 6 benchmarks, R² validado de 0,373 (0,413 com métrica de capacidade); tarefas com muitas ferramentas sofrem overhead multiagente; retornos decrescentes quando o agente único já é forte; faixa de +80,8% a -70,0% — [arXiv 2512.08296](https://arxiv.org/abs/2512.08296); contradiz em contagem de configurações e R² (180 e 0,513) o [blog do Google](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/)
- Os números de ganho e perda por tipo de tarefa batem nas duas fontes (cerca de +81% e -70%).

### Inferences
- A discrepância 180/0,513 contra 260/0,373 provavelmente reflete versões diferentes do paper; usar o arXiv como mais recente e citar o blog só para o 17,2x/4,4x (que o resumo do arXiv não traz em número).
- Regra prática: se a tarefa é sequencial ou o agente único já passa bem, não usar multiagente; usar quando decomponível, e com verificação central.

### Gaps
- Overhead de coordenação em percentuais e o limiar de saturação de capacidade não aparecem nas páginas lidas; não li o PDF completo de 2512.08296.
- Não li benchmarks multiagente de SWE-bench especificamente (além de CAID/ParallACT).

## 4. Padrões de orquestração e seleção do melhor de N

### Takeaway
Hierárquico com escrita única e verificador separado é o padrão mais bem sustentado; para testar muitas ideias e entregar só a melhor ao humano, best-of-N com verificador funciona, mas a qualidade do verificador limita o ganho (e testes de execução gerados pelo agente enganam).

### Cited Findings
- Padrões (Anthropic): paralelização com voting para confiança, orquestrador-workers quando subtarefas são imprevisíveis, avaliador-otimizador quando há critério claro — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Handoff (OpenAI Agents SDK) transfere o controle da conversa; para entrada estruturada a um especialista sem transferir, usar agent-as-tool; por padrão o destino vê o histórico completo, com `input_filter` opcional — [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/handoffs/)
- Best@16 no SWE-bench Verified (500 problemas): rubricas agênticas sem execução 40,6% (Qwen3-32B) e 54,2% (Qwen3-Coder-30B); testes agênticos 33,6% e 49,0%; autoconsistência 33,2% e 47,6%; aleatório@16 22,6% e 39,6%; oráculo@16 51,4% e 65,6%. Custo por instância ~US$0,29 (rubricas) contra US$0,52 (testes) — [arXiv 2601.04171](https://arxiv.org/html/2601.04171v1)
- Busca guiada em tempo de teste: Qwen2.5-Coder 32B foi de 37,6% (só interno) para 46,0% com busca externa (orçamento 8) no SWE-bench Verified; seleção só por execução piorou no orçamento 8 por falsos positivos do código de reprodução; desempate por ORM estabilizou; nos casos mais difíceis, orçamento maior reduziu levemente a acurácia — [arXiv 2503.23803](https://arxiv.org/pdf/2503.23803v1)
- Cognition usa revisor de contexto limpo que raciocina a partir do diff, mais ciclo código-revisão antes do humano — [Cognition](https://cognition.com/blog/multi-agents-working)
- Debate/votação: o MAST registra verificação incorreta (9,1%) e ausente (8,2%) como modos frequentes, mas também comuns em execuções bem-sucedidas, ou seja, nem sempre fatais — [arXiv 2503.13657 (PDF)](https://arxiv.org/pdf/2503.13657)

### Inferences
- Desenho sugerido: N variantes concorrentes em worktrees isoladas, filtro por testes existentes, verificador cego que pontua pelo diff e por rubrica derivada do repositório (sem ver o raciocínio do autor), depois um desempate; há um teto (oráculo) bem acima do que o verificador alcança, então esperar ganho parcial.
- Verificadores baseados em testes escritos pelo mesmo agente não devem ser o único sinal.

### Gaps
- Não encontrei evidência direta sobre torneio de seleção (eliminatórias par a par) nem sobre debate multiagente em código; "tournament selection" fica sem fonte aqui.
- Resultados de best-of-N são de modelos abertos pequenos; não confirmei para modelos de fronteira.

## 5. Frameworks e protocolos: lições sobre estado, handoff e durabilidade

### Takeaway
Os frameworks codificam: estado explícito e persistido por thread, handoff como transferência de controle com filtro de histórico, e agentes-como-ferramenta para delegação estruturada; protocolos separam ferramenta (MCP) de colaboração entre agentes (A2A).

### Cited Findings
- LangGraph: checkpointers salvam o estado do grafo por `thread_id` (conversa, human-in-the-loop, time travel, tolerância a falha); stores guardam memória entre threads; InMemorySaver perde tudo ao reiniciar (usar Postgres/Sqlite); subgrafos têm namespace de checkpoint próprio, então o pai pode não ver mudanças de imediato — [LangGraph docs](https://docs.langchain.com/oss/python/langgraph/durable-execution)
- OpenAI Agents SDK: handoffs ficam dentro de uma única execução; guardrails de entrada só no primeiro agente e de saída só no agente final; histórico aninhado não redige dados sensíveis — [OpenAI Agents SDK](https://openai.github.io/openai-agents-python/handoffs/)
- A2A vs MCP: MCP é "vertical" (ferramentas/recursos para um agente, frequentemente sem estado); A2A é "horizontal" (agentes opacos, com estado, conversas multi-turno entre equipes) — [A2A docs](https://a2a-protocol.org/latest/topics/a2a-and-mcp/)
- Anthropic: lead persiste plano fora do contexto; checkpoint e retomada em vez de reinício — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)

### Inferences
- Para o enxame: estado em arquivos versionados (plano, brief, resultado por L-NNN) cumpre o papel de checkpoint/store; handoff deve passar brief fechado e não o histórico inteiro, a menos que se queira contexto compartilhado.

### Gaps
- Não consegui ler as páginas de Google ADK nem de ciclo de vida de tarefas A2A; a página de durabilidade do LangGraph lida não cobriu determinismo/idempotência nem interrupts.

## 6. Decomposição, propriedade de arquivos, conflitos e fila quando o humano é o gargalo

### Takeaway
Dividir por área independente com dono único, isolar em worktrees, integrar de forma sequencial e testada; e proteger a atenção humana com triagem, evidência obrigatória e PRs pequenos.

### Cited Findings
- Isolamento real por worktree supera restrição por instrução (63,3 contra 55,5 no PaperBench); mais engenheiros nem sempre ajuda (8 piorou em relação a 4) — [arXiv 2603.21489](https://arxiv.org/html/2603.21489v1)
- Pós-merge recupera pouco; handoff sequencial ou atribuição explícita de propriedade fecha boa parte da lacuna, mas não escala para grandes bases; 23% dos handoffs contraditórios sobrescreveram o trabalho anterior — [arXiv 2611.00314](https://arxiv.org/pdf/2611.00314)
- Gargalo humano (opinião e dados de fornecedores, junho/2026): leitura e verificação ficaram o gargalo; Faros (mar/2026) relata tempo mediano de revisão +441,5% e PRs de agente ~51% maiores; reportado por quem vende no setor; CodeRabbit (dez/2025) achou ~1,7x mais problemas em PRs coescritos por IA — [Addy Osmani](https://addyosmani.com/blog/agentic-code-review/)
- Práticas recomendadas: revisão em camadas por risco, pré-revisão por IA (ideal dois revisores de desenho diferente), exigir evidência (propósito, saída de testes) antes da revisão, PRs pequenos, ler mudanças de teste com mais atenção porque agentes podem ajustar asserções, CI estrito, humano dono do merge, triagem por risco — [Addy Osmani](https://addyosmani.com/blog/agentic-code-review/)
- Sem limite nem triagem, o lead pode gerar enxame excessivo (50 subagentes para consulta simples) — [Anthropic Engineering](https://www.anthropic.com/engineering/multi-agent-research-system)

### Inferences
- Backpressure para o Sentinel: limitar propostas abertas por revisão do João (fila com teto), subir só as N melhores após o verificador, ordenar por risco/impacto e recusar propostas sem testes e métricas; limitar workers ao número de áreas realmente independentes (4 foi o ponto bom no CAID, não extrapolar).
- Fronteira de propriedade deve incluir interfaces compartilhadas: quem muda contrato muda antes, sequencialmente, e os demais rebaseiam.

### Gaps
- Não achei estudo que quantifique fila e backpressure com revisor humano único; as recomendações acima são opinião de praticantes e inferência.
- Faros, CodeRabbit e GitClear foram lidos apenas via citação de segunda mão no artigo de Osmani.
