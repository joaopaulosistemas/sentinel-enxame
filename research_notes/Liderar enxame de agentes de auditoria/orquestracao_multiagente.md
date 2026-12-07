# Orquestração de muitos agentes de IA em paralelo num mesmo software

Nota de cobertura: as páginas de Anthropic (pesquisa multiagente, compilador C), a doc de agent teams do Claude Code e o arXiv do MAST foram lidas com sucesso. A ferramenta de leitura de páginas bateu no limite de uso no meio da sessão. Por isso NÃO consegui ler: Cognition ("Don't Build Multi-Agents" e "Multi-agents working"), Cursor ("Scaling agents", "Self-driving codebases"), "Building effective agents", a doc de subagents do Claude Code e o texto da LangChain. Os links aparecem nos resultados de busca e estão em Lacunas, sem afirmações sobre o conteúdo.

## 1. O que a Anthropic publicou (sistema de pesquisa multiagente, compilador C, agent teams, subagentes)

### Takeaway
Três relatos primários convergem. Um orquestrador com trabalhadores paralelos rende muito em trabalho amplo e paralelizável, mas custa cerca de 15x mais tokens e a própria Anthropic diz que serve mal para a maioria das tarefas de código. O projeto do compilador mostra o outro extremo: 16 agentes sem orquestrador, coordenados por lock files em git e por um verificador quase perfeito. A doc de agent teams recomenda 3-5 agentes, tarefas autocontidas e donos de arquivo distintos.

### Cited Findings
**Sistema de pesquisa multiagente (Anthropic Engineering)**
- Arquitetura orquestrador-trabalhadores: um agente líder (Opus 4) planeja e cria subagentes (Sonnet 4) em paralelo; o líder grava o plano em memória externa porque o contexto acima de 200 mil tokens é truncado. — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- O líder Opus 4 com subagentes Sonnet 4 superou o Opus 4 sozinho em 90,2% na avaliação interna. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Custo: agentes usam cerca de 4x os tokens de um chat; sistemas multiagente, cerca de 15x. Só vale quando o valor da tarefa paga o desempenho extra. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- No BrowseComp, três fatores explicaram 95% da variância de desempenho; só o uso de tokens explicou 80%. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Bom encaixe: trabalho amplo e muito paralelizável, informação maior que uma janela de contexto, muitas ferramentas complexas. Mau encaixe: a maioria das tarefas de código e tudo que exige contexto compartilhado. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Brief para subagente deve trazer objetivo, formato de saída, orientação de ferramentas/fontes e limites claros; instruções vagas geraram buscas duplicadas e lacunas. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Regras de esforço embutidas no prompt do líder: busca simples = 1 agente com 3-10 chamadas; comparação direta = 2-4 subagentes com 10-15 chamadas cada; pesquisa complexa = mais de 10 subagentes com responsabilidades divididas. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Falhas observadas: criar 50 subagentes para consulta simples, buscar sem fim fontes inexistentes, excesso de atualizações distraindo outros agentes, trabalho duplicado por delegação vaga, preferir fontes SEO a fontes autoritativas. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Subagentes devem escrever saídas em arquivo/sistema de arquivos e devolver só uma referência leve, evitando perda de informação ao relatar tudo via líder. Em conversas longas: resumir fases concluídas, guardar o essencial fora do contexto e passar a subagentes novos com contexto limpo. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Execução síncrona cria gargalo: o líder não consegue orientar subagentes e um subagente lento bloqueia tudo. Assíncrono aumenta complexidade de coordenação e propagação de erro. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Erros se compõem: use checkpoints retomáveis em vez de reiniciar; rastreamento completo em produção ajuda a depurar não determinismo. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Avaliação: começar com cerca de 20 consultas reais (mudanças iniciais têm efeito grande, p. ex. de 30% para 80%); juiz LLM com rubrica (precisão factual, de citação, completude, qualidade de fontes, eficiência); testes humanos ainda pegam casos que a automação perde; em agentes que mudam estado, julgar o estado final, não os passos exatos. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)
- Um agente que testava ferramentas e reescrevia descrições falhas de MCP reduziu o tempo de tarefa em 40%. — [mesma fonte](https://www.anthropic.com/engineering/multi-agent-research-system)

**Compilador C com 16 agentes em paralelo (Anthropic Engineering)**
- Escala: 16 agentes, cerca de 2.000 sessões do Claude Code em duas semanas, cerca de 2 bilhões de tokens de entrada e 140 milhões de saída, pouco menos de US$ 20 mil; resultado: compilador Rust de 100 mil linhas que compila o Linux 6.9 em x86, ARM e RISC-V. — [Anthropic, building a C compiler](https://www.anthropic.com/engineering/building-c-compiler)
- Claims por arquivo de lock: o agente "pega um lock" gravando um arquivo de texto em `current_tasks/`; o git arbitra: se dois agentes pegam a mesma tarefa, o segundo é forçado a escolher outra. Depois de cada tarefa o agente faz pull, merge, push e remove o lock; conflitos de merge são frequentes e o Claude os resolve. — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- Design deliberadamente mínimo: sem agente orquestrador, sem outra comunicação entre agentes, sem gestão de metas de alto nível; cada agente escolhe o "próximo problema mais óbvio". — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- Falha de paralelismo: numa tarefa monolítica (kernel Linux) todos os agentes batiam no mesmo bug, o corrigiam e sobrescreviam as mudanças uns dos outros. Correção: usar o GCC como oráculo conhecido, compilando aleatoriamente a maior parte dos arquivos com GCC e o resto com o compilador do agente, para que cada agente atacasse arquivos diferentes. — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- Qualidade do verificador é o fator central: "é importante que o verificador da tarefa seja quase perfeito, senão o Claude resolverá o problema errado". — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- Poluição de contexto: imprimir poucas linhas, mandar detalhes para arquivos de log, erros fáceis de grep (ERROR e o motivo na mesma linha). Cegueira de tempo: saída de progresso esparsa e opção `--fast` que roda amostra aleatória (determinística por agente, aleatória entre VMs). — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- CI foi adicionada tarde, porque o Claude passou a quebrar funcionalidades existentes com frequência ao adicionar novas. — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- Papéis especializados: um agente removia código duplicado, outro melhorava desempenho do compilador, outro eficiência do código gerado, outro criticava o design como desenvolvedor Rust, outro cuidava da documentação. — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)
- Limites: o autor concluiu que o compilador "chegou perto dos limites das capacidades do Opus"; correções frequentemente quebravam o que existia; ficou dependente do GCC em partes (assembler, linker, fase 16-bit). — [mesma fonte](https://www.anthropic.com/engineering/building-c-compiler)

**Agent teams do Claude Code (doc oficial)**
- Arquitetura: líder + colegas (cada um com contexto próprio) + lista de tarefas compartilhada + caixa de correio (mailbox) em arquivos JSON. O histórico do líder NÃO é herdado; o colega recebe CLAUDE.md, MCP, skills e o prompt de spawn. — [Claude Code docs, agent teams](https://code.claude.com/docs/en/agent-teams)
- Tarefas têm estados pendente/em andamento/concluída e dependências; tarefas bloqueadas não são auto-reivindicadas; a reivindicação usa file locking para evitar corrida. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Quando usar: pesquisa e revisão, módulos novos com donos separados, depuração com hipóteses concorrentes, coordenação entre camadas. Para tarefas sequenciais, edição do mesmo arquivo ou muitas dependências, uma sessão única ou subagentes funcionam melhor. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Tamanho: comece com 3-5 colegas; "três colegas focados costumam superar cinco dispersos"; custo de tokens cresce linearmente. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Dimensionamento de tarefa: pequena demais = overhead de coordenação; grande demais = trabalho longo sem check-in; ideal = unidade autocontida com entregável claro (função, arquivo de teste, revisão); 5-6 tarefas por colega. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Conflito de arquivos: dois colegas editando o mesmo arquivo sobrescrevem um ao outro; dê a cada um um conjunto próprio de arquivos. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Portões de qualidade por hooks: `TeammateIdle`, `TaskCreated` e `TaskCompleted` com saída 2 devolvem feedback e impedem criar/concluir/ficar ocioso. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Planejar antes de implementar: colega em modo plano envia pedido de aprovação ao líder; ressalva: se o modo de permissão não foi alterado, o Claude Code aprova o plano automaticamente sem o líder revisar. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Modos de falha documentados: colegas param cedo após erros; o líder pode dar a equipe por encerrada antes de tudo concluído ou começar a implementar em vez de esperar; status de tarefa pode atrasar e bloquear dependentes; sem retomada de colegas in-process; sem equipes aninhadas; uma equipe por sessão. Orientação: monitorar e redirecionar, não deixar rodar sem supervisão por muito tempo. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)
- Subagentes vs equipes: subagentes devolvem resultado ao chamador (custo menor); equipes trocam mensagens entre si (custo maior). Comece por pesquisa/revisão sem escrever código. — [mesma fonte](https://code.claude.com/docs/en/agent-teams)

### Inferences
- Para um enxame de auditoria no Sentinel, a leitura é que auditoria é "trabalho de leitura amplo", o encaixe bom do sistema de pesquisa; a escrita (patches) é o ponto frágil, onde valem donos de arquivo, lock e verificador forte.
- O achado "tokens explicam 80% da variância" sugere que parte do ganho do multiagente é simplesmente mais orçamento; o líder deve medir ganho por token, não só por agente.
- O padrão "sem orquestrador + lock + git" do compilador depende de tarefas homogêneas e de um verificador externo forte; um enxame que precisa de critérios de aceite subjetivos (auditoria) provavelmente precisa de líder que confere portões, como já está no CLAUDE.md do repositório.
- O aviso de auto-aprovação de plano nos agent teams reforça que "aprovação" automática não é revisão independente.

### Gaps
- "Building effective agents" (Anthropic) e a doc de subagentes do Claude Code não foram lidas nesta sessão (limite de uso da ferramenta de leitura); não há citação aqui sobre orchestrator-workers/evaluator-optimizer nesses textos.
- Não verifiquei se há relato oficial adicional da Anthropic de projetos paralelos além do compilador C (a busca devolveu também matérias de terceiros: InfoQ, The Register, Futurum, que não li).

## 2. Contra e a favor de multiagente (Cognition e outros) e quando cada um vale

### Takeaway
A única evidência lida aqui que se alinha ao lado "contra" é da própria Anthropic: multiagente ingênuo custa 15x, e código com contexto compartilhado é mau encaixe. Não consegui ler a Cognition nem o contraponto da LangChain, então o argumento específico "ações carregam decisões implícitas" fica sem citação.

### Cited Findings
- Anthropic: multiagente rende em tarefas amplas e paralelizáveis, e é mau encaixe para a maioria das tarefas de código e para tarefas que exigem contexto compartilhado. — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Doc de agent teams: tarefas sequenciais, edição do mesmo arquivo ou muitas dependências favorecem sessão única ou subagentes. — [Claude Code docs](https://code.claude.com/docs/en/agent-teams)
- Para investigação com causa incerta, hipóteses concorrentes em paralelo combatem o "ancoramento" de uma investigação sequencial. — [Claude Code docs](https://code.claude.com/docs/en/agent-teams)
- Existe o post "Don't Build Multi-Agents" (Cognition), um follow-up "Multi-agents working" (Cognition) e um texto "How and when to build multi-agent systems" (LangChain) — apenas títulos/URLs vistos em busca: [Cognition](https://cognition.com/blog/dont-build-multi-agents), [Cognition follow-up](https://cognition.ai/blog/multi-agents-working), [LangChain](https://www.langchain.com/blog/how-and-when-to-build-multi-agent-systems).

### Inferences
- Regra prática consistente com as fontes lidas: paralelizar leitura/pesquisa/revisão à vontade; paralelizar escrita só com fronteiras de arquivo claras e um verificador externo.
- Se a tarefa tem decisões acopladas (mesmo módulo, mesmo contrato), um agente só com contexto único tende a vencer o enxame.

### Gaps
- Conteúdo dos argumentos da Cognition (e se mudaram em 2026 no follow-up) não lido: ferramenta de leitura indisponível. Precisa ser lido antes do relatório final.
- Relatos da OpenAI e do Google DeepMind sobre orquestração não foram buscados.

## 3. Taxonomia de falhas (MAST) e mitigações para um líder

### Takeaway
MAST (arXiv 2503.13657) catalogou 14 modos de falha em 3 categorias a partir de 1.642 traços de 7 frameworks. Falhas de especificação/design, desalinhamento entre agentes e verificação fraca dividem o problema quase igualmente; correções estruturais (papel decisor final, passo de verificação) superaram ajustes de prompt isolados.

### Cited Findings
- Dados: 1.642 traços anotados, 7 frameworks multiagente, quatro famílias de modelos; taxonomia construída de 150 traços com anotadores humanos (kappa 0,88); anotador LLM (o1, few-shot) com 94% de acurácia (kappa 0,77). — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- FC1 Problemas de design do sistema: desobedecer a especificação da tarefa (11,8%), desobedecer a especificação de papel (1,5%), repetição de passos (15,7%), perda de histórico de conversa (2,8%), desconhecer condições de término (12,4%). — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- FC2 Desalinhamento entre agentes: reinício de conversa (2,2%), não pedir esclarecimento (6,8%), desvio de tarefa (7,4%), retenção de informação (0,85%), ignorar a entrada de outro agente (1,9%), descompasso raciocínio-ação (13,2%). — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- FC3 Verificação de tarefa: término prematuro (6,2%), verificação ausente ou incompleta (8,2%), verificação incorreta (9,1%). — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- Inconsistência na própria fonte: as parcelas por categoria aparecem como 44,2/32,3/23,5% na Figura 1 e 41,8/36,9/21,3% na legenda da Figura 4 (210 traços); as porcentagens por modo acima vêm do texto da Seção 4. — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- Mitigações testadas: dar a palavra final a um "CEO" no ChatDev, cerca de +9,4% de sucesso; adicionar passo de verificação de alto nível, cerca de +15,6%. — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- Prompt vs estrutura: correções táticas de prompt são inconsistentes entre modelos; no caso AG2 com GPT-4 o prompt melhor ajudou (84,75 para 89,75) mas a nova topologia não (p = 0,4); os autores concluem que as falhas pedem melhor design de sistema e que ganhos grandes podem exigir mudanças combinadas. — [arXiv 2503.13657](https://arxiv.org/abs/2503.13657)
- Falhas de verificação aparecem também no compilador: verificador deve ser quase perfeito e CI foi necessária contra regressões. — [Anthropic, compilador C](https://www.anthropic.com/engineering/building-c-compiler)

### Inferences
- Mapeamento falha para mitigação prática do líder (inferência minha sobre as fontes):
  - Desobedecer especificação / desvio de tarefa: brief com critérios de aceite verificáveis e limites explícitos; conferir contra o brief na entrega.
  - Repetição de passos / não saber quando parar: orçamento de chamadas e critério de término no brief (como as regras de esforço da Anthropic).
  - Descompasso raciocínio-ação: exigir evidência (saída de teste, diff) e não o relato do agente.
  - Não pedir esclarecimento: dar ao trabalhador um canal para devolver "bloqueado: pergunta X" em vez de adivinhar.
  - Perda de histórico / reinício: estado em arquivo (plano, quadro de tarefas), handoff com resumo.
  - Verificação ausente, incorreta ou prematura: revisor independente com contexto próprio e portões executáveis (hooks TaskCompleted, CI), nunca só autorrelato.
- O ganho de +15,6% por verificação reforça colocar o esforço de engenharia do líder em portões, não em mais agentes.

### Gaps
- Não li o texto completo (apenas os primeiros 100 mil de 138 mil caracteres, via resumo): apêndices, exemplos de traços e a análise por framework ficaram fora.
- Não busquei trabalhos posteriores (2025-2026) sobre falhas multiagente além do MAST.

## 4. Padrões (orquestrador-trabalhadores, quadro de tarefas, locks, handoff, memória) e o que escala ou quebra com 10+ agentes

### Takeaway
Com as fontes lidas: o quadro de tarefas com lock em arquivo e git escalou a 16 agentes quando as tarefas eram independentes e havia oráculo de teste; quebrou quando todos atacavam o mesmo problema. Orquestrador e equipes dependem de limites de arquivo e de verificação; a doc oficial recomenda começar com 3-5.

### Cited Findings
- Orquestrador-trabalhadores com plano em memória externa e saídas por arquivo: [Anthropic, pesquisa multiagente](https://www.anthropic.com/engineering/multi-agent-research-system).
- Quadro de tarefas compartilhado + dependências + auto-reivindicação com file locking, mailbox para mensagens: [Claude Code docs](https://code.claude.com/docs/en/agent-teams).
- Claim por lock file em git (`current_tasks/`), merge/push frequente, sem orquestrador, 16 agentes: [Anthropic, compilador C](https://www.anthropic.com/engineering/building-c-compiler).
- Quebra com tarefa monolítica: agentes repetem a mesma correção e se sobrescrevem; solução foi particionar o espaço de trabalho com oráculo: [Anthropic, compilador C](https://www.anthropic.com/engineering/building-c-compiler).
- Revisor/crítico independente como papel fixo (agente que critica o design, agente de duplicação, agente de documentação): [Anthropic, compilador C](https://www.anthropic.com/engineering/building-c-compiler).
- Revisão em paralelo com lentes distintas (segurança, desempenho, testes) para evitar que um único revisor fique preso a um tipo de problema: [Claude Code docs](https://code.claude.com/docs/en/agent-teams).
- Handoff de contexto: colega não herda a conversa do líder, então o prompt de spawn precisa carregar o contexto da tarefa: [Claude Code docs](https://code.claude.com/docs/en/agent-teams). Em conversas longas, resumir e passar a subagente novo: [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system).
- Limites de escala: custo linear com colegas, mais coordenação e conflito, retornos decrescentes; sem equipes aninhadas, uma equipe por sessão, um líder fixo: [Claude Code docs](https://code.claude.com/docs/en/agent-teams).
- Gargalo de execução síncrona (líder espera o subagente mais lento): [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system).

### Inferences
- O que provavelmente escala a 10+: trabalho de leitura/auditoria por escopo disjunto (módulo, regra, arquivo), com saída em arquivo e relatório curto de volta; locks por tarefa; verificador executável.
- O que provavelmente quebra: vários agentes escrevendo no mesmo arquivo; líder único relatando todo o conteúdo (estouro de contexto); aprovação automática de planos; tarefas sem oráculo; ausência de CI.
- No modelo do Sentinel (cada trabalho em `trabalho/L-NNN/`, proposta em `propostas/L-NNN/`) o isolamento por diretório já evita a colisão de arquivos; o risco remanescente é duplicação entre tarefas e conflito no momento da subida, o que pede um registro de claims simples.

### Gaps
- Lições de Cursor (planejadores/trabalhadores/juiz, falha do lock, navegador construído por centenas de agentes) não lidas; só títulos em busca: [Cursor, scaling agents](https://cursor.com/blog/scaling-agents), [Cursor, self-driving codebases](https://cursor.com/blog/self-driving-codebases). Números e conclusões não devem ser citados sem leitura.
- Sem dados quantitativos primários sobre onde exatamente degrada acima de 10 agentes, exceto o caso dos 16 agentes do compilador.
- Memória compartilhada (além de arquivos/plano) não encontrada em fonte primária lida.

## 5. Como escrever o brief de uma tarefa e dimensionar esforço

### Takeaway
As fontes lidas dão quatro elementos de brief (objetivo, formato de saída, orientação de ferramentas/fontes, limites), regras explícitas de esforço no prompt e tarefas autocontidas de tamanho médio com entregável claro.

### Cited Findings
- Brief: objetivo, formato de saída, orientação de ferramentas e fontes, limites claros; vago gera duplicação e lacuna: [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system).
- Regras de esforço no prompt: 1 agente e 3-10 chamadas (simples); 2-4 subagentes e 10-15 chamadas cada (comparação); 10+ subagentes (complexo): [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system). Heurísticas em vez de regras rígidas; começar amplo e afunilar: mesma fonte.
- Simular o agente passo a passo com os prompts e ferramentas exatos para achar falhas antes de rodar: mesma fonte.
- Prompt de spawn deve incluir detalhes da tarefa (caminho, foco, tecnologias, formato do relato com severidade): [Claude Code docs](https://code.claude.com/docs/en/agent-teams).
- Tarefa ideal: unidade autocontida com entregável claro (função, arquivo de teste, revisão); 5-6 por colega; pedir ao líder para dividir mais se houver poucas: [Claude Code docs](https://code.claude.com/docs/en/agent-teams).
- Dar ao agente um verificador e saída enxuta: poucas linhas, detalhes em log, erro grepável, amostra rápida determinística: [Anthropic, compilador C](https://www.anthropic.com/engineering/building-c-compiler).
- Julgar o estado final contra checkpoints em vez de passos exatos: [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system).

### Inferences
- Modelo de brief sugerido (síntese minha): (1) objetivo em uma frase e por quê; (2) escopo: arquivos/diretórios permitidos e proibidos; (3) critérios de aceite executáveis (comando de teste e resultado esperado); (4) formato da saída e onde gravar; (5) orçamento (chamadas/tempo) e condição de parada; (6) o que fazer se bloqueado (devolver pergunta, não adivinhar); (7) o que já foi decidido e não deve ser reaberto.
- Dimensionar pelo risco de acoplamento: quanto mais decisões compartilhadas, menos agentes e mais contexto no brief.

### Gaps
- Guia de escrita de brief específico do Claude Code para subagentes (campo description, restrição de ferramentas) não lido nesta sessão.
- Sem estudo quantitativo comparando formatos de brief; as regras acima são orientações dos autores, não resultados experimentais, exceto os números de esforço da Anthropic, que são heurísticas declaradas.
