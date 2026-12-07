# Lacunas de orquestração multiagente (Cognition, Cursor, Anthropic, LangChain)

Nota de método: as páginas foram lidas via WebFetch, que devolve resumo gerado por modelo pequeno, não o texto bruto. Números e citações abaixo são os que o resumo trouxe; conferir no original antes de citar literalmente. Data de referência: 06/12/2026.

## 1. Cognition: "Don't Build Multi-Agents" e "Multi-Agents: What's Actually Working"

### Takeaway
A tese de 2025 era que subagentes paralelos tomam decisões implícitas conflitantes por não compartilharem contexto, então o padrão é agente linear de thread única. Em abril de 2026 a Cognition recuou para uma classe estreita: agentes contribuem com inteligência, mas as escritas ficam em uma única linha.

### Cited Findings
- "Don't Build Multi-Agents" (Walden Yan, jun/2025): arquiteturas em que subagentes trabalham em paralelo e têm resultados combinados são frágeis em produção; Swarm (OpenAI) e AutoGen (Microsoft) são criticados por promoverem o padrão. — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Princípio 1: compartilhar contexto, e traços completos do agente, não só mensagens isoladas. Princípio 2: ações carregam decisões implícitas, e decisões conflitantes geram resultado incoerente. — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Exemplo do Flappy Bird: um subagente fez fundo estilo Super Mario, outro um pássaro com movimento diferente; o agente final tem de conciliar duas interpretações incompatíveis. Passar a tarefa original ajuda pouco, pois conversas reais são multi-turno e cheias de detalhes implícitos. — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Alternativas recomendadas: agente linear de thread única; ou linear com compressão de contexto por modelo dedicado (descrita como "hard to get right"; a Cognition chegou a fazer fine-tuning de um modelo menor). Ambas ainda esbarram em limites de contexto. — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Sobre Claude Code (em 2025): subagentes não rodam em paralelo com o principal e geralmente só respondem perguntas bem definidas, sem escrever código, o que evita decisões conflitantes. — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Seguimento (Walden Yan, 22/04/2026): agora funciona uma classe mais estreita, "agents contribute intelligence to a task while writes stay single-threaded". Motivadores: modelos mais agentic, crescimento de uso (Devin em grandes empresas cerca de 8x em 6 meses), usuários fazendo scripts para gerenciar vários Devins e custo disparado. — [Cognition](https://cognition.com/blog/multi-agents-working)
- Padrão 1, code-review loop: Devin Review acha em média 2 bugs por PR, cerca de 58% severos; funciona melhor com revisor de contexto limpo, sem o histórico do autor, e a "ponte de comunicação" entre os dois é crítica. — [Cognition](https://cognition.com/blog/multi-agents-working)
- Padrão 2, "Smart Friend": modelo menor consulta um mais forte como ferramenta. Não funcionou bem com SWE-1.5; SWE-1.6 melhorou, mas ainda aquém; combinando modelos de fronteira (Claude e GPT) há ganhos reais em cenários difíceis. — [Cognition](https://cognition.com/blog/multi-agents-working)
- Padrão 3, delegação hierárquica: Devin gerente divide e coordena Devins filhos, com muito trabalho de engenharia de contexto; enxames não estruturados são "mostly a distraction"; modelo proposto "map-reduce-and-manage". — [Cognition](https://cognition.com/blog/multi-agents-working)
- Limitações: enxames que escrevem em paralelo seguem com pouca adoção; problemas abertos são de comunicação (quando o modelo fraco escala, como passar contexto sem sobrecarregar o receptor); o autor espera que treinamento resolva parte. — [Cognition](https://cognition.com/blog/multi-agents-working)

### Inferences
- Para o enxame de auditoria: leitura/análise paralela com revisor de contexto limpo se encaixa no que a Cognition endossa em 2026; escrita (patches) deve ficar com um único escritor. Isso combina com a regra do repo de que só a subida escreve no Sentinel.
- O que "mudou depois" é mais o escopo permitido (escrita single-threaded + contribuição paralela) do que uma reversão da tese de contexto compartilhado.

### Gaps
- Não li o texto bruto dos dois posts, só resumos; o dia exato do primeiro post vem do resumo ("12/06/2025", lido como 12 de junho de 2025, formato não confirmado).
- Não confirmei a nota de rodapé sobre post da Anthropic "no dia seguinte" (citada só no resumo).

## 2. Cursor: "Scaling agents" e "Towards self-driving codebases"

### Takeaway
Cursor tentou coordenação por lock em arquivo compartilhado (falhou), depois papéis fixos (rígido demais), e terminou com planners recursivos e workers isolados sem integrador central, aceitando uma taxa pequena de erro por throughput.

### Cited Findings
- Arquitetura do "Scaling agents": planners exploram o código e criam tarefas (podem criar sub-planners); workers pegam uma tarefa, empurram mudanças e não coordenam com outros workers; um judge decide ao fim de cada ciclo se continua, e a iteração seguinte começa do zero. — [Cursor, Scaling agents](https://cursor.com/blog/scaling-agents)
- Falhas: locks em arquivo compartilhado seguravam agentes (20 agentes caíam a vazão de "two or three"); sistema frágil (falha com lock, readquirir, editar sem lock). Controle otimista de concorrência era mais robusto, mas sem hierarquia os agentes ficaram avessos a risco e fizeram mudanças pequenas. — [Cursor, Scaling agents](https://cursor.com/blog/scaling-agents); [Cursor, Self-driving](https://cursor.com/blog/self-driving-codebases)
- Números do "Scaling agents": centenas de agentes concorrentes e "trillions of tokens"; navegador em cerca de uma semana, mais de 1 milhão de linhas em cerca de 1.000 arquivos (código "fastrender" no GitHub); migração Solid para React com +266K/-193K edições em mais de 3 semanas (passou no CI, exige revisão); renderização de vídeo 25x mais rápida (versão Rust aceita); em andamento: Java LSP (7,4K commits, 550K LoC), emulador Windows 7 (14,6K commits, 1,2M LoC), Excel (12K commits, 1,6M LoC). — [Cursor, Scaling agents](https://cursor.com/blog/scaling-agents)
- Lições: modelo importa (GPT-5.2 melhor em trabalho autônomo longo; Opus 4.5 tende a parar cedo e pegar atalhos; um modelo por papel); um papel de integrador criou mais gargalo do que resolveu; estrutura de meio-termo (pouca gera conflito e deriva, muita gera fragilidade); "the prompts matter more" que harness e modelos; reinícios periódicos combatem deriva e visão de túnel. — [Cursor, Scaling agents](https://cursor.com/blog/scaling-agents)
- "Towards self-driving codebases" (Wilson Lin, 5/fev/2026): papéis fixos (Planner, Executor, Workers, Judge) melhoraram responsabilização, mas ficaram rígidos e limitados pelo worker mais lento; remover planner independente e judge levou a executor com comportamentos patológicos (dormir aleatoriamente, recusar planejar, declarar conclusão prematura). — [Cursor, Self-driving](https://cursor.com/blog/self-driving-codebases)
- Design final: root planner dono do escopo (não programa); subplanners recursivos; workers em cópia própria do repo, sem comunicação lateral, entregando handoff ao planner que pediu; integrador central removido ("hundreds of workers and one gate"). — [Cursor, Self-driving](https://cursor.com/blog/self-driving-codebases)
- Números: pico de cerca de 1.000 commits por hora, cerca de 10M de tool calls em uma semana, várias centenas de agentes por máquina, sem intervenção humana após iniciar. — [Cursor, Self-driving](https://cursor.com/blog/self-driving-codebases)
- Trade-off: exigir 100% de correção por commit serializava; aceitaram taxa de erro pequena e estável com passe de reconciliação para um branch "green" final. Disco virou gargalo (compilações simultâneas, vários GB/s). — [Cursor, Self-driving](https://cursor.com/blog/self-driving-codebases)
- Lições de prompt: restrições funcionam melhor que instruções ("No TODOs, no partial implementations"); números concretos ("Generate 20-100 tasks") dão escopo maior que "many tasks"; instruções vagas levam a explorar funcionalidades obscuras; timeouts explícitos e filosofia de dependências ajudaram (reestruturar em vários crates elevou o throughput "multiple times"). — [Cursor, Self-driving](https://cursor.com/blog/self-driving-codebases)

### Inferences
- A lição transferível ao Sentinel: hierarquia de planner/subplanner com workers isolados e handoff estruturado, sem lock compartilhado e sem integrador único. Já a tolerância a erro por throughput do Cursor conflita com os portões da Cabeça; no Sentinel o portão fica, porque a main é do João.
- Cursor mistura leitura e escrita em larga escala; o enxame de auditoria é mais próximo de leitura, então o risco de conflito é menor.

### Gaps
- Resumos via WebFetch; o resumo do "Self-driving" disse não resumir o post anterior, então a comparação fina entre os dois vem de duas leituras separadas.
- Data de publicação de "Scaling agents" não obtida.
- Métricas de qualidade (taxa de erro, aprovação do navegador) não aparecem nos resumos.

## 3. Anthropic: "Building effective agents" e doc de subagents do Claude Code

### Takeaway
Cinco padrões de workflow mais agentes autônomos, com a regra de só adicionar complexidade quando comprovadamente melhora o resultado. A doc de subagents dá controle por subagente de modelo, ferramentas e permissões, com ressalvas de precedência.

### Cited Findings
- Post de 19/12/2024; nota no topo diz que boa parte do cenário de ferramentas mudou desde então e aponta para "how we built Claude Managed Agents" e a doc de Managed Agents. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Bloco básico: LLM aumentado com retrieval, ferramentas e memória. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Prompt chaining: etapas sequenciais com checagens programáticas; para tarefas que decompõem em subtarefas fixas; troca latência por precisão. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Routing: classifica e encaminha a tarefa especializada; categorias distintas; ex.: perguntas simples a modelo menor e mais barato. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Parallelization: sectioning (subtarefas independentes) e voting (mesma tarefa várias vezes, ex.: revisão de código com vários prompts para vulnerabilidades). — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Orchestrator-workers: subtarefas não pré-definidas, determinadas pelo orquestrador; para mudanças imprevisíveis em vários arquivos. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Evaluator-optimizer: um LLM gera, outro avalia em loop; exige critérios claros e ganho mensurável de refinamento. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Agentes autônomos: para problemas abertos em ambientes confiáveis; custo maior e erros acumulados; testar em sandbox com guardrails e condições de parada. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Conselhos: começar com APIs diretas; frameworks podem esconder prompts e dificultar depuração; ACI com poka-yoke (ex.: caminhos absolutos), documentação de ferramenta como docstring para dev júnior; princípios de simplicidade e transparência. — [Anthropic](https://www.anthropic.com/engineering/building-effective-agents)
- Subagents (Claude Code): só `name` e `description` obrigatórios; campos incluem `tools`/`disallowedTools` (negação aplicada primeiro), `model` (sonnet, opus, haiku, fable, ID completo ou inherit), `permissionMode`, `maxTurns`, `skills`, `mcpServers`, `hooks`, `memory`, `background`, `isolation: worktree`, `effort`. — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)
- Precedência do modelo: parâmetro por invocação, depois campo `model`, depois `CLAUDE_CODE_SUBAGENT_MODEL`, depois o modelo da conversa; `CLAUDE_CODE_SUBAGENT_MODEL_FORCE=1` força um modelo e ignora o campo. — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)
- Permissões: se a principal está em `bypassPermissions`, `acceptEdits` ou `auto`, ela prevalece sobre o `permissionMode` do subagente; em `plan`, o subagente fica em plan; `deny: ["Agent(Explore)"]` bloqueia tipos; subagentes de plugin ignoram `hooks`, `mcpServers` e `permissionMode`. — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)
- Escopos por prioridade: managed settings, flag `--agents`, `.claude/agents/`, `~/.claude/agents/`, plugin. — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)
- Execução: subagentes personalizados começam em background por padrão (`CLAUDE_CODE_FORK_SUBAGENT=0` para esperar); retomada via `SendMessage`; transcrições em `~/.claude/projects/{project}/{sessionId}/subagents/`. — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)
- Aninhamento: a página atual permite subagentes criarem subagentes até 3 níveis por padrão (`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH`; 1 desativa) e até 20 simultâneos (`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS`); subagentes carregam CLAUDE.md, exceto Explore e Plan. — [Claude Code docs](https://code.claude.com/docs/en/sub-agents)

### Inferences
- Mapeamento ao Sentinel: parallelization/voting para auditorias por lente; orchestrator-workers para a Cabeça e os papéis em `.claude/agents/`; evaluator-optimizer para o portão de proposta. Roteamento por modelo (haiku para triagem, modelo forte para síntese) é viável via campo `model`.
- Premissa comum de que "subagentes não criam subagentes" está desatualizada segundo a doc atual; vale fixar a profundidade explicitamente se o enxame depender disso.

### Gaps
- Doc de subagents truncada (lidos 100 mil de 114.526 caracteres); seção final sobre auto-compactação não lida.
- Não li o post "how we built Claude Managed Agents" nem a doc de Managed Agents, que a Anthropic indica como abordagem atual.
- Não li o post da Anthropic sobre o sistema de pesquisa multiagente, apenas a menção via LangChain.

## 4. LangChain: "How and when to build multi-agent systems"

### Takeaway
Harrison Chase (16/06/2025) conclui que Cognition e Anthropic convergem: engenharia de contexto é crítica e sistemas de leitura são mais fáceis que de escrita.

### Cited Findings
- Cada subagente precisa de objetivo, formato de saída, orientação de ferramentas/fontes e limites; instruções vagas geraram trabalho duplicado e lacunas (relato da Anthropic, via LangChain). — [LangChain](https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems)
- Leitura é mais paralelizável; escrita exige combinar saídas. No Claude Research, multiagente cuida da pesquisa e a síntese fica com um agente principal. — [LangChain](https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems)
- Funcionam em tarefas amplas e paralelas, com informação além de uma janela e muitas ferramentas; consomem mais tokens; não indicados quando todos precisam do mesmo contexto ou há muitas dependências, "como a maioria das tarefas de programação". — [LangChain](https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems)
- Produção: execução durável com retomada, observabilidade, avaliação começando com cerca de 20 casos, LLM-as-judge e testes humanos. — [LangChain](https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems)
- Viés: o texto promove LangGraph e LangSmith. — [LangChain](https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems)

### Inferences
- Auditoria é predominantemente leitura, o caso favorável; a síntese do relatório deve ficar com um agente (a Cabeça).

### Gaps
- Dados do post original da Anthropic sobre pesquisa multiagente (números de ganho e custo de tokens) não lidos.
