# Design de agentes individuais: prompts de papel, engenharia de contexto, ferramentas, skills, memória e harnesses de longa duração

Nota de pesquisa (data de referência: 2026-12-07). Todas as páginas foram lidas via WebFetch (resumo gerado por modelo pequeno, não texto integral). Marcação: [MEDIDO] = dado experimental; [OPINIÃO] = recomendação de fornecedor sem medição publicada. Citações literais com menos de 15 palavras; o resto é paráfrase.

## 1. O que dizem os posts de engenharia da Anthropic e a documentação do Claude Code?

### Takeaway
A Anthropic converge em: prompt mínimo no "altitude certa", poucos exemplos canônicos, ferramentas poucas, sem sobreposição e com respostas enxutas, contexto carregado sob demanda, e para tarefas longas um arquivo de progresso + lista de features em JSON + commits. Regras sem exceção devem sair do prompt e virar hook/permissão. A maior parte é [OPINIÃO] de fornecedor, com poucos números medidos (multi-agente e descrição de ferramenta).

### Cited Findings
- Altitude certa: nem lógica if-else frágil, nem orientação vaga; organizar seções com tags XML ou cabeçalhos Markdown; começar com prompt mínimo no melhor modelo e só acrescentar instruções/exemplos conforme falhas observadas [OPINIÃO] — [Effective context engineering (2025-09-29)](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Preferir poucos exemplos diversos e canônicos em vez de uma lista de regras para casos de borda [OPINIÃO] — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Ferramentas autocontidas, robustas a erro, com escopo claro e mínima sobreposição; se um humano não sabe escolher a ferramenta, o agente também não [OPINIÃO] — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Contexto just-in-time: guardar referências leves (caminhos, queries) e carregar no momento do uso; híbrido (um pouco carregado antes) costuma ser melhor — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Compactação: resumir perto do limite e reiniciar; ajustar primeiro por recall, depois por precisão; limpar resultados antigos de ferramentas é a forma mais leve. Compactação para conversa longa, anotações para trabalho iterativo com marcos, multiagente para trabalho paralelo — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Subagentes com janela limpa devolvem resumos condensados, tipicamente 1.000–2.000 tokens — [Effective context engineering](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- Ferramentas (2025-09-11): nomes com prefixo por serviço/recurso (ex. `asana_search`); parâmetros inequívocos (`user_id`, não `user`); descrições escritas como briefing a um novato, com formatos de consulta e termos implícitos explícitos; campos de alto sinal em vez de IDs crus; enum `response_format` (conciso/detalhado); paginação, filtro e truncamento com padrões sensatos; Claude Code limita respostas de ferramenta a 25.000 tokens; erros que ensinam a corrigir a chamada; poucas ferramentas de alto impacto em vez de muitas sobrepostas — [Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
- Avaliação de ferramentas: tarefas realistas com desfecho verificável, evitar verificadores estritos demais, conjunto de teste separado, ler transcrições — [Writing tools for agents](https://www.anthropic.com/engineering/writing-tools-for-agents)
- ACI (2024-12-19): dar tokens para o modelo "pensar" antes de se comprometer; formatos próximos do texto natural da internet; tornar o erro difícil (poka-yoke), p.ex. exigir caminhos absolutos eliminou erros com caminhos relativos; incluir exemplos de uso, bordas e fronteira entre ferramentas parecidas — [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- Padrões: simplicidade primeiro; agentes precisam de "ground truth" do ambiente a cada passo e de condições de parada (máx. de iterações); orquestrador-trabalhadores e avaliador-otimizador (só com critérios claros) — [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents)
- Harness de longa duração (2025-11-26): agente inicializador cria `init.sh`, `claude-progress.txt`, commit inicial e lista de features toda marcada como falhando; agentes seguintes fazem uma feature por vez, testam ponta a ponta, commitam e atualizam o progresso; lista em JSON (não Markdown) porque o modelo tende a sobrescrever menos; só o campo `passes` pode mudar; instrução citada: proibido remover ou editar testes — [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Rotina de início de sessão: `pwd`, git log, arquivo de progresso, lista de features, subir servidor, teste básico antes de trabalho novo. Testar com automação de navegador como usuário; testes unitários e curl sozinhos deixaram passar falhas fim a fim — [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Falhas e correções documentadas: declarar vitória cedo (lista de features), deixar bugs/progresso sem registro (commits + notas), marcar pronto sem testar (autoverificação), perder tempo descobrindo como rodar (init.sh) — [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Sistema multiagente de pesquisa (2025-06-13): o orquestrador deve dar a cada subagente objetivo, formato de saída, orientação de ferramentas/fontes e limites; instruções curtas causaram trabalho duplicado e tarefas mal lidas; regras explícitas de escala de esforço evitaram supergasto; o líder salva o plano em memória externa porque contexto acima de 200 mil tokens é truncado; subagentes escrevem em arquivo e devolvem referência leve — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Medido na mesma fonte (avaliação interna da Anthropic, não replicada): uso de tokens explicou 80% da variância de desempenho no BrowseComp; multiagente usa ~15x tokens de um chat; líder Opus 4 + subagentes Sonnet 4 superou Opus 4 sozinho em 90,2%; reescrever descrição de ferramenta com agente testador reduziu 40% do tempo das tarefas seguintes — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Formato de subagente no Claude Code: Markdown com frontmatter YAML (`name`, `description` obrigatórios; `tools`, `disallowedTools`, `model`, `memory`, `permissionMode`, `maxTurns`, `skills`, `hooks`, `isolation`, `effort` etc.); o corpo é o system prompt; o subagente começa com janela nova, sem histórico, e recebe só a mensagem de delegação + CLAUDE.md + git status — [Subagents docs](https://code.claude.com/docs/en/sub-agents)
- `description` decide quando delegar: mantê-la curta e mover detalhe para o corpo (carregado só na execução); `tools: Read, Grep, Glob, Bash` ainda permite alterar arquivos via Bash; restrição por `tools` é aplicada pelo harness, não pedida em prompt — [Subagents docs](https://code.claude.com/docs/en/sub-agents), [Best practices](https://code.claude.com/docs/en/best-practices)
- Aninhamento: por padrão um subagente pode criar subagentes até três níveis; `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` desliga. (Atenção: contradiz a crença comum de que subagentes não criam subagentes.) — [Subagents docs](https://code.claude.com/docs/en/sub-agents)
- Memória de subagente (`memory: project|user|local`): diretório `MEMORY.md` por agente; as primeiras 200 linhas ou 25KB entram no prompt; `project` é o escopo recomendado — [Subagents docs](https://code.claude.com/docs/en/sub-agents)
- CLAUDE.md: curto; só o que o modelo não deduz do código; cada linha consome atenção em toda tarefa; se uma linha é ignorada, enfatizar com IMPORTANT provavelmente não resolve (arquivo longo demais ou é regra sem exceção, que deve virar hook); regras sem exceção vão para hooks/permissões; regras por área vão em `.claude/rules/` com `paths:` — [Best practices](https://code.claude.com/docs/en/best-practices)
- Verificação: dar ao agente um comando de verificação; revisor em subagente novo não é influenciado pelo raciocínio que produziu o código; delegar a mesma tarefa a um subagente não melhora a resposta, mas um revisor fresco ajuda — [Best practices](https://code.claude.com/docs/en/best-practices)
- Skills: `SKILL.md` com frontmatter, só a `description` fica sempre no contexto; corpo carregado ao invocar; manter abaixo de 500 linhas; detalhes em arquivos de apoio; descrição no padrão "O que faz. Use quando..." com o caso principal primeiro (truncada em 1.536 caracteres); skill serve para procedimento, CLAUDE.md para fato; skill com `context: fork` roda em subagente e precisa ser autocontida — [Skills docs](https://code.claude.com/docs/en/skills)

### Inferences
- Para os papéis do enxame, o corpo do arquivo deve ser curto e só conter o que o modelo não infere do repositório; procedimentos longos (portões, formato de proposta) pertencem a skills ou a arquivos lidos sob demanda.
- Regras "nunca" do Worker (nunca dar push, nunca editar testes) devem ser reforçadas por permissão/hook e `disallowedTools`, não apenas por prosa.
- "Só leitura" do Verificador via `tools: Read, Grep, Glob` ainda vaza se `Bash` estiver liberado; para verificador cego, retirar Write/Edit e controlar Bash.
- A lista de features em JSON com campo `passes` mapeia diretamente para o ledger de portões que a Cabeça confere.

### Gaps
- Seção "best practices" do doc de subagentes foi cortada na leitura; não li o restante (offset 100000+).
- Não li o post específico da Anthropic sobre prompting de modelos recentes (guia de prompting da API) nem "Claude Code best practices" de 2025; a versão atual do doc é de 2026 e cita modelos que não verifiquei.

## 2. O que dizem os outros líderes (OpenAI, Google ADK, Cognition, Cursor, LangChain, Manus)?

### Takeaway
Há convergência em instruções decompostas em passos com ramos para casos de borda, poucas ferramentas distintas, contexto compartilhado total entre agentes (Cognition) e contexto como recurso a gerenciar (LangChain: write/select/compress/isolate; Manus: cache, arquivo como memória, recitação). Divergência: Cognition desaconselha multiagente paralelo; a Anthropic o usa com ressalvas de custo. Não obtive material primário de Google ADK nem de Cursor.

### Cited Findings
- OpenAI (sem data na cópia lida): basear instruções em SOPs existentes, quebrar material denso em passos pequenos, cada passo mapeado a ação ou saída específica, e cobrir casos de borda com ramos condicionais — [OpenAI, practical guide](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- OpenAI: não há limite fixo de ferramentas; alguns agentes lidam bem com mais de 15, outros erram com menos de 10 sobrepostas; o problema é similaridade; melhorar nomes, parâmetros e descrições antes de dividir em vários agentes; maximizar um único agente antes de multiagente; padrões "manager" (agentes como ferramentas) e descentralizado (handoff) — [OpenAI, practical guide](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- OpenAI: guardrails em camadas e intervenção humana ao exceder tentativas ou em ações irreversíveis — [OpenAI, practical guide](https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf)
- Cognition (2025-06-12): compartilhar contexto completo (traços do agente, não só mensagens) e lembrar que ações carregam decisões implícitas; subagentes com suposições não compartilhadas geram resultados conflitantes; recomenda agente linear de thread única, com um modelo separado para comprimir histórico em tarefas longas; chama multiagente paralelo de frágil em 2025 [OPINIÃO] — [Cognition, Don't build multi-agents](https://cognition.com/blog/dont-build-multi-agents)
- LangChain (2025-07-02): quatro estratégias (write, select, compress, isolate); modos de falha de contexto citados de Drew Breunig: envenenamento, distração, confusão, conflito; excesso de ferramentas com descrições sobrepostas atrapalha; RAG sobre descrições de ferramentas melhoraria a seleção (o post cita ganho de 3x vindo de artigos, não verificado por mim) — [LangChain, Context engineering](https://www.langchain.com/blog/context-engineering-for-agents)
- Manus (2025-07-18): taxa de acerto do KV-cache como métrica principal; prefixo estável (um timestamp no início quebra o cache); contexto só de acréscimo e serialização determinística; custo de ~10x entre token em cache e não; mascarar ferramentas em vez de remover no meio da tarefa; prefixos consistentes de nome (`browser_`, `shell_`); sistema de arquivos como memória, com compressão restaurável (manter a URL); reescrever `todo.md` para recitar o objetivo em tarefas de ~50 chamadas; manter erros no contexto; variar formatação para evitar imitação de exemplos repetitivos [OPINIÃO de prática, sem ablação publicada] — [Manus, Context engineering lessons](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)

### Inferences
- A tensão Cognition x Anthropic resolve-se por desenho: o orquestrador deve repassar ao Worker o contexto decisório (restrições, decisões já tomadas), não só a tarefa; e Worker/Verificador devem ser isolados de propósito (verificador cego) apenas onde a independência é o objetivo.
- Prefixo do prompt estável (sem data/IDs variáveis no começo do arquivo de papel) favorece cache; dados variáveis (L-NNN, data) devem vir no fim ou na mensagem de delegação.
- Evitar um único exemplo repetido no arquivo de papel, pois o modelo o imita; usar 2–3 exemplos variados.

### Gaps
- Google ADK e Cursor: não consultei; não há fonte nas notas. Registrar como lacuna, não inferir.
- Documentação do Agents SDK da OpenAI (hierarquia de instruções, nome de ferramentas) não foi lida; só o guia em PDF, sem data visível.

## 3. O que a pesquisa recente diz sobre instruções em contexto longo, tamanho do prompt, context rot e memória?

### Takeaway
Medições independentes mostram que o desempenho cai com o tamanho do contexto e com o número de instruções, com viés de primazia (instruções iniciais pesam mais). Memória externa e curadoria de contexto são tratadas como capacidade central de agentes longos, mas a evidência específica sobre arquivos de progresso/checklists vem de relatos de fornecedores.

### Cited Findings
- [MEDIDO] Chroma "Context Rot" (2025-07-14), 18 modelos (Claude, GPT, Gemini, Qwen): o desempenho cai com a entrada maior mesmo em tarefas simples; um distrator já reduz, quatro reduzem mais; menor similaridade pergunta-agulha acelera a queda; em LongMemEval, prompts focados (~300 tokens) superaram prompts completos (~113 mil tokens); haystacks embaralhados foram melhores que os coerentes — [Chroma](https://www.trychroma.com/research/context-rot)
- [MEDIDO] IFScale (arXiv 2507.11538, 2025-07-15): 500 instruções de inclusão de palavra-chave, 20 modelos de 7 provedores; melhores modelos chegam a só ~68% de acurácia na densidade máxima; três padrões de degradação conforme tamanho/raciocínio; viés de primazia, instruções iniciais seguidas com mais confiabilidade. Atenção: tarefa sintética de palavras-chave, não regras de engenharia — [IFScale](https://arxiv.org/abs/2507.11538)
- [MEDIDO, avaliação interna] Anthropic: o uso de tokens explicou 80% da variância no BrowseComp — contexto maior de trabalho útil ajuda, mas contexto irrelevante prejudica (Chroma); a diferença é a qualidade do contexto — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Survey de memória de agentes (arXiv 2602.06052, v1 2026-01-14, v4 2026-08-04): taxonomia por substrato (paramétrico vs. externo), mecanismo (sensorial, trabalho, episódico, semântico, procedural) e sujeito (usuário vs. experiência do agente); descreve a explosão de contexto em codificação agêntica e gestão de memória como capacidade aprendível — [Survey de memória](https://arxiv.org/abs/2602.06052)
- Resultados de busca apontam outros trabalhos de 2026 (arXiv 2602.19320 "Anatomy of Agentic Memory", 2603.07670, 2512.13564), mas não os li — [Anatomy of Agentic Memory](https://arxiv.org/abs/2602.19320) (apenas título lido nos resultados)

### Inferences
- Colocar as regras mais críticas no começo do arquivo de papel (primazia) e limitar o total de regras; regras acima de umas poucas dezenas competem entre si (extrapolação do IFScale, não medida em regras de código).
- Entregar ao Verificador somente o que ele precisa (patch, critérios), não o histórico inteiro, reduz distração e preserva a cegueira.
- Resumos de handoff curtos (1–2 mil tokens) e arquivos de estado (progresso, features) são o mecanismo prático de memória entre sessões.

### Gaps
- Não achei estudo controlado que meça o efeito de comprimento do arquivo de papel (CLAUDE.md/AGENTS.md) na taxa de sucesso em tarefas de engenharia; só opinião de fornecedor. Não afirmo existência de tal estudo.
- "Lost in the middle" original (2023) fora do período pedido; não lido.
- Papers de 2026 sobre memória: só o survey foi lido; os demais ficam sem conteúdo.

## 4. Modos comuns de falha de prompts de papel e correções

### Takeaway
As falhas recorrentes são: prompt vago ou excessivo, regras contraditórias, regras sem motivo, estado oculto, ferramentas sobrepostas, declarar vitória sem verificar e delegação sem contexto. Correções existentes: exemplos canônicos, verificação executável, estado em arquivo, regras determinísticas via hooks, descrições de ferramenta iterativas.

### Cited Findings
- Delegação curta demais gera tarefas mal interpretadas e trabalho duplicado; corrigir com objetivo, formato, ferramentas/fontes e limites — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Orquestrador gastando demais em tarefa simples (50 subagentes), buscando sem parar, subagentes se atrapalhando; corrigir com regras de escala de esforço e divisão clara — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Declarar vitória cedo, marcar pronto sem teste, deixar estado sem registro — [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Linha ignorada em CLAUDE.md: arquivo longo ou regra sem exceção; enfatizar não resolve, usar hook — [Best practices](https://code.claude.com/docs/en/best-practices)
- Conflito/contradição e confusão de contexto como categorias de falha — [LangChain](https://www.langchain.com/blog/context-engineering-for-agents)
- Ferramentas sobrepostas e nomes de parâmetro ambíguos — [Writing tools](https://www.anthropic.com/engineering/writing-tools-for-agents)
- Exemplos repetitivos viram ruta imitada — [Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus)
- Subagentes com suposições não compartilhadas divergem — [Cognition](https://cognition.com/blog/dont-build-multi-agents)
- Descrever arquitetura e layout no CLAUDE.md é antipadrão, pois o agente lê o repositório — [Best practices](https://code.claude.com/docs/en/best-practices)

### Inferences
- "Regra sem motivo": a documentação consultada não mede o efeito de incluir o porquê; o conselho de motivar regras vem de prática geral. A skills doc chega a dizer para escrever o que fazer, não como ou por quê, em skills; isso tensiona com a prática comum. Tratar como decisão a testar, não como fato.
- "Estado oculto" (o agente depende de algo que só estava na conversa) resolve-se com arquivos de estado e mensagem de delegação autocontida.
- Instruções positivas (o que fazer) com um motivo curto, mais "nunca" apenas para limites reais, são o que as fontes sugerem na prática; nenhuma das páginas lidas mede positivo vs. negativo. Lacuna.

### Gaps
- Nenhuma fonte lida mede positivo vs. negativo nem "com motivo" vs. "sem motivo".

## 5. Template concreto recomendado para o arquivo de definição de subagente

### Takeaway
Sem template oficial único; o que as fontes sustentam é: frontmatter enxuto e restritivo, corpo curto com missão, entradas, passos, critérios de pronto, formato de saída e limites; detalhes extensos em skills. O template abaixo é síntese (inferência), não citação.

### Cited Findings
- Formato de arquivo e campos de frontmatter — [Subagents docs](https://code.claude.com/docs/en/sub-agents)
- Ingredientes de delegação: objetivo, formato de saída, orientação de ferramentas, limites — [Multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Verificação executável e revisor fresco — [Best practices](https://code.claude.com/docs/en/best-practices)
- Estado em arquivo: progresso, features em JSON, git — [Effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

### Inferences
Template sintetizado (adaptar; testar com falhas observadas antes de crescer):

```markdown
---
name: <papel>
description: <o que faz>. Use quando <gatilho>.   # curta
tools: <allowlist mínima>            # Worker: Read, Edit, Bash(testes); Verificador: sem Edit/Write
disallowedTools: <o que nunca>       # reforço do harness, não só prosa
model: <leve p/ tarefa simples; forte p/ orquestrar/verificar>
maxTurns: <teto>
---
# Missão (1-3 frases: resultado e para quem)
# Entradas que você recebe / o que NÃO recebe (verificador: não vê o raciocínio do Worker)
# Passos (poucos, em ordem; início: ler progresso e git log; fim: atualizar progresso)
# Critério de pronto (comando verificável; lista de portões; só marcar ok após rodar)
# Formato de saída (campos fixos; resumo curto; arquivos por referência)
# Limites e escalonamento (o que nunca fazer + motivo curto; quando parar e pedir ao humano)
# 2-3 exemplos variados e curtos
```

Aplicação por papel (inferência):
- Cabeça/orquestrador: escala de esforço explícita, delegação com objetivo + formato + limites + decisões já tomadas, plano salvo em arquivo, confere portões, não aprova no lugar do humano.
- Worker: uma tarefa por vez, ler estado ao iniciar, testar antes de declarar pronto, não editar testes para passar, entregar patch + testes + métricas, progresso em arquivo.
- Verificador cego: receber só patch e critérios, rodar os comandos, relatar falhas com evidência, sem permissão de escrita, sem ver o raciocínio do Worker.

### Gaps
- Nenhum estudo compara templates de arquivo de papel; a estrutura acima não foi validada experimentalmente. Recomenda-se medir com as falhas reais do enxame.
