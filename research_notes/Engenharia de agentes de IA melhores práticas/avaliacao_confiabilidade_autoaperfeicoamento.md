# Avaliação, confiabilidade e autoaperfeiçoamento de agentes LLM (posição: dezembro de 2026)

Nota de método: o acesso web funcionou nesta rodada. Foram lidas as páginas de resumo (abstracts) dos artigos e as páginas dos posts; o WebFetch devolve resumos feitos por modelo pequeno, então números vêm dessas leituras e não do PDF integral. Itens não lidos estão em Gaps. Os posters do NeurIPS 2026 citados em verificadores são de workshop (menos revisados); tratar como evidência preliminar.

## Como avaliar agentes (Anthropic, trajetória vs resultado, pass@k vs pass^k, juízes LLM, testes passando não bastam)

### Takeaway
A prática consolidada é: graders de código onde der, juiz LLM calibrado contra humanos onde precisar de nuance, avaliar o estado final (resultado) e não o caminho, medir confiabilidade com pass^k, e manter suítes de regressão separadas das de capacidade. A METR mostrou que passar nos testes automáticos superestima muito o que mantenedores aceitariam.

### Cited Findings
- Anthropic (publicado 2026-01-09; metadados mostram modificação em 2026-10-18): graders de código são rápidos, baratos e reproduzíveis, mas frágeis; graders por modelo são flexíveis, porém não determinísticos e exigem calibração; humanos são o padrão-ouro, caros e lentos — [Anthropic, Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Mesmo post: pass@k é a chance de pelo menos um sucesso em k tentativas e sobe com k; pass^k é a chance de todas as k tentativas darem certo e cai com k (exemplo: 75% por tentativa dá cerca de 42% em 3 tentativas) — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Mesmo post: evals de capacidade começam com taxa baixa ("morro a escalar"); evals de regressão devem ficar perto de 100% e pegar retrocessos; evals de capacidade maduros podem "graduar" para a suíte de regressão; suíte em 100% satura e deixa de dar sinal — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Mesmo post, trajetória vs resultado: a transcrição é o registro completo; o resultado é o estado final do ambiente (o agente dizer "voo reservado" não basta, a reserva tem de existir no banco); recomenda avaliar o que o agente produziu, não o caminho exato — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Mesmo post, juízes LLM: calibrar contra especialistas humanos; dar opção "Unknown" ao juiz; um juiz por dimensão; revisão humana só ocasional quando o sistema estiver robusto — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Mesmo post, higiene: começar com 20 a 50 tarefas tiradas de falhas reais; 0% de sucesso em muitas tentativas costuma indicar tarefa quebrada, não agente incapaz; escrever solução de referência; cobrir casos "deve agir" e "não deve agir"; ambiente limpo a cada tentativa; crédito parcial; graders resistentes a trapaça; ler transcrições — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Sistema multiagente de pesquisa da Anthropic (2025-06-13): começaram com cerca de 20 consultas reais porque efeitos grandes aparecem em amostras pequenas; um único prompt de juiz LLM pontua precisão factual, citações, completude, qualidade das fontes e eficiência de ferramentas; testadores humanos acharam falhas que a automação perdeu (agente preferindo fazendas de conteúdo SEO a fontes confiáveis) — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- tau-bench (arXiv 2406.12045, 2024-06): sucesso é medido comparando o estado do banco ao final com um estado-meta anotado; propõe pass^k; GPT-4o acertava menos de 50% das tarefas e tinha pass^8 abaixo de 25% no domínio de varejo — [arXiv](https://arxiv.org/abs/2406.12045)
- METR (2026-03-10, Whitfill, Wu, Becker, Rush): 296 patches de IA que passaram no grader automático do SWE-bench Verified foram revisados às cegas por 4 mantenedores de 3 repositórios (scikit-learn, Sphinx, pytest); a taxa de aprovação do grader ficou em média cerca de 24 pontos percentuais acima da taxa de merge dos mantenedores, depois de normalizar pela linha de base de patches humanos (47 patches humanos já mesclados; cerca de 68% foram aprovados); sem normalizar, a diferença foi de cerca de 35 pontos — [METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)
- Mesma nota: motivos de rejeição vão de qualidade de código a falha funcional e quebra de outro código; para Claude Sonnet 4.5, o horizonte de tempo foi de cerca de 50 min pelo grader e de cerca de 8 min pela revisão de mantenedores; a tendência de melhora dos merges foi cerca de 9,6 pontos por ano mais lenta, mas só significativa a 10% e frágil — [METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)
- Ressalvas da própria METR: não é prova de limite fundamental de capacidade (o agente teve uma tentativa, sem feedback); amostra de 1 benchmark, 3 de 12 repositórios, 95 de 500 issues; CI indisponível e revisores instruídos a ignorar requisitos de teste; modelo mais novo testado foi Sonnet 4.5; checagem pequena achou 1 falso negativo do grader em 27 — [METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)
- Hamel Husain (FAQ de evals, acessado 2026-12): validar o juiz contra rótulos humanos de passa/falha com TPR e TNR, usando conjunto de teste retido; um juiz por modo de falha; rótulos binários em vez de escala 1 a 5; análise de erros como atividade mais importante (anotar ao menos 30 traces antes de pedir ajuda a um agente; cerca de 100 traces diversos para descoberta); revisão a cada 2 a 4 semanas — [Hamel Husain](https://hamel.dev/blog/posts/evals-faq/)
- Mesma fonte, armadilhas: métricas genéricas (utilidade, coerência, ROUGE) enganam; escrever rubrica antes de olhar dados; buscar 100% de aprovação (sugere que 70% pode indicar eval que estressa o sistema); notas compostas ponderadas que escondem o que mudou; sobreajustar o juiz ao conjunto dev — [Hamel Husain](https://hamel.dev/blog/posts/evals-faq/)
- SWE-Bench Pro (arXiv 2509.16941): 1.865 problemas de 41 repositórios, divididos em conjunto público, retido (held-out) e comercial, descrito como resistente a contaminação; tarefas podem exigir horas a dias de um engenheiro — [arXiv](https://arxiv.org/abs/2509.16941)
- Viés de autopreferência: avaliadores LLM reconhecem as próprias saídas e as pontuam mais alto, e a força do viés se correlaciona linearmente com a capacidade de autorreconhecimento (Panickssery et al., 2024-04) — [arXiv](https://arxiv.org/abs/2404.13076)

### Inferences
- Para o enxame: "testes do Sentinel passaram" é só o portão mínimo (equivalente ao grader automático da METR); a Cabeça e o João fazem o papel dos mantenedores. Vale registrar, por proposta, também o que o João rejeitou e por quê, para medir a distância entre portão automático e aprovação humana ao longo do tempo.
- pass^k é a métrica adequada para "o enxame entrega proposta boa de forma consistente"; pass@k mascara a variância.
- Resultado final (patch aplicado, testes, métricas) deve ser o alvo do grader; a trajetória serve para diagnóstico.

### Gaps
- Guias de avaliação da OpenAI e do Google: não lidos nesta rodada (limite de chamadas).
- Eugene Yan: não lido.
- O FAQ de Hamel Husain foi lido só até cerca de 100 mil dos 161 mil caracteres; a seção de CI/produção não foi vista.
- Não foi verificado se a METR publicou replicação posterior com modelos mais novos que Sonnet 4.5.

## Desenho de verificadores (verificação cega, assimetria, processo vs resultado, agent-as-a-judge, modos de falha)

### Takeaway
Cegar o verificador e somar juízes LLM não resolve o problema: os erros são correlacionados. A evidência mais recente (posters NeurIPS 2026, preliminares) aponta que só um sinal do ambiente, como execução de testes, muda o quadro, e mesmo assim o juiz às vezes o desautoriza.

### Cited Findings
- Agent-as-a-Judge (arXiv 2410.10934, ICML 2025): sistemas agênticos avaliam outros agentes dando feedback sobre o processo inteiro; testado no DevAI (55 tarefas, 365 requisitos hierárquicos); os autores afirmam que supera o LLM-as-a-Judge e é tão confiável quanto a avaliação humana de referência — [arXiv](https://arxiv.org/abs/2410.10934)
- Poster "Neither Blinding Nor a Jury..." (NeurIPS 2026, 64.800 chamadas de verificação, 4 modelos): dizer ao modelo que ele escreveu a resposta mudou a falsa aprovação em menos de 1 ponto percentual; quando o modelo de fato escreveu a resposta, aprovou os próprios erros 11,9 pontos a mais; reescrever em prosa de outro modelo não mudou o veredito; mais juízes não ajudaram onde não há checagem executável; só sinal de ambiente (execução) alterou o quadro, mas juízes o desautorizaram em cerca de 1 em 10 chamadas e menos de 8% dessas decisões se confirmaram — [NeurIPS 2026](https://neurips.cc/virtual/2026/178251)
- Poster "Three Agents Are Not Three Verifiers" (NeurIPS 2026): um trio de modelos diferentes falha junto em 17,0% dos candidatos, contra 3,0% se fossem independentes (5,7 vezes mais); em 141 candidatos de 47 repositórios Python, a falha conjunta foi 19,2%, e um painel de seis modelos ainda ficou em 8,5%; mandar discordâncias para pytest aceitou 8,5% dos errados e 78,9% dos corretos, contra 13,6% e 45,1% ao mandar para outro modelo; candidatos otimizados contra três juízes chegaram a 55,0% de aceitos-mas-errados — [NeurIPS 2026](https://neurips.cc/virtual/2026/171491)
- Poster "A Second Judge is Not a Second Opinion" (NeurIPS 2026, estudo qualitativo com 315 falas): dois juízes de pesos abertos concordaram entre si (kappa 0,879) mas só cerca de 0,19 com humanos; confiança média de 0,94 a 0,95 com acurácia de 0,41 a 0,46; a escolha do juiz variou o macro-F1 de 0,385 a 0,751 — [NeurIPS 2026](https://neurips.cc/virtual/2026/172889)
- Autoverificação sem sinal externo: no Reflexion e no Self-Refine o feedback vem do próprio modelo ou de sinais de tarefa (ver próxima seção); a evidência acima indica que o ganho depende de existir sinal do ambiente — [NeurIPS 2026](https://neurips.cc/virtual/2026/178251)
- Anthropic: os agentes de codificação de longa duração marcavam funcionalidades como prontas sem teste ponta a ponta, e melhoraram quando instruídos a testar como usuário via automação de navegador — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

### Inferences
- Um verificador "cego" (sem ver quem escreveu) não basta; o que reduz erro é diversidade qualitativa da checagem: executar testes, rodar o código, comparar com estado real. Um segundo agente do mesmo modelo que o autor tende a compartilhar pontos cegos.
- Regra prática para o enxame: discordância ou incerteza entre agentes deve escalar para execução de testes ou para o João, não para mais um juiz LLM.
- Proteger o verificador da otimização: se o autor ou o processo de evolução vê o veredito do juiz repetidamente, ele passa a otimizar contra o juiz (55% de aceitos-mas-errados no estudo).

### Gaps
- Não foram lidos artigos sobre recompensa de processo vs resultado (PRM vs ORM) nem sobre assimetria de verificação / verificação em tempo de teste.
- Os três posters são de workshop; não foi checado se há versão arXiv completa e revisada.
- Sicofância de juízes especificamente (tendência a concordar com o autor): sem fonte primária lida; só o viés de autopreferência acima.

## Agentes que se aperfeiçoam (Reflexion, Self-Refine, ACE, Voyager, DGM, DSPy/GEPA, riscos e salvaguardas)

### Takeaway
Os métodos entregam ganhos medidos em benchmarks (de dezenas de pontos no DGM a poucos pontos em GEPA/ACE), mas quase sempre medidos contra o próprio benchmark de otimização. As salvaguardas documentadas são sandbox, limite de tempo, arquivo auditável com rollback e supervisão humana; a literatura lida fala pouco de reward hacking.

### Cited Findings
- Reflexion (arXiv 2303.11366): melhora agentes por feedback verbal guardado em memória episódica, sem atualizar pesos; HumanEval pass@1 de 91% contra 80% do estado da arte anterior com GPT-4 — [arXiv](https://arxiv.org/abs/2303.11366)
- Self-Refine (arXiv 2303.17651): o mesmo LLM gera, critica e refina; em 7 tarefas, melhora de cerca de 20% absolutos em média segundo os autores, com GPT-3.5, ChatGPT e GPT-4 — [arXiv](https://arxiv.org/abs/2303.17651)
- Voyager (arXiv 2305.16291): biblioteca crescente de habilidades em código executável; 3,3 vezes mais itens únicos, 2,3 vezes mais distância percorrida e marcos da árvore tecnológica até 15,3 vezes mais rápidos que o estado da arte anterior — [arXiv](https://arxiv.org/abs/2305.16291)
- ACE, Agentic Context Engineering (arXiv 2510.04618, aceito no ICLR 2026): trata o contexto como "playbook" que evolui por geração, reflexão e curadoria, com atualizações estruturadas e incrementais para evitar "colapso de contexto" por reescrita; +10,6% em benchmarks de agentes e +8,6% em finanças sobre baselines fortes; no AppWorld iguala o agente de produção do topo da média geral e o supera no split mais difícil com modelo menor de código aberto; adapta-se sem rótulos, usando feedback natural de execução — [arXiv](https://arxiv.org/abs/2510.04618)
- Darwin Gödel Machine (arXiv 2505.22954, ICLR 2026): o agente modifica o próprio código e valida cada mudança empiricamente nos benchmarks, mantendo um arquivo (árvore) de agentes gerados; SWE-bench de 20,0% para 50,0% e Polyglot de 14,2% para 30,7%; melhorias incluíram ferramentas de edição, gestão de contexto longo e mecanismos de revisão por pares — [arXiv](https://arxiv.org/abs/2505.22954)
- Salvaguardas do DGM: sandbox, limite de tempo por execução, escopo restrito à própria base Python do agente, rede limitada, monitoramento de desempenho e mudanças, e arquivo com linhagem rastreável que permite auditoria e rollback; os autores dizem não ter achado comportamento malicioso nos agentes gerados, e citam como riscos mudanças otimizadas para o benchmark que adicionam vulnerabilidades e lógica ininteligível crescente — [arXiv HTML v3](https://arxiv.org/html/2505.22954v3)
- GEPA (arXiv 2507.19457, ICLR 2026 oral): otimizador de prompts que amostra trajetórias, reflete em linguagem natural e combina lições da fronteira de Pareto; em seis tarefas é em média 6% melhor que GRPO (até 20%) usando até 35 vezes menos rollouts, e supera o MIPROv2 em mais de 10% (+12% de acurácia no AIME-2025) — [arXiv](https://arxiv.org/abs/2507.19457)
- Otimizar contra juízes repetidos produz candidatos aceitos-mas-errados (55,0% no estudo de verificadores) — evidência indireta de risco de overfitting ao avaliador — [NeurIPS 2026](https://neurips.cc/virtual/2026/171491)
- Hamel Husain alerta que repetir ajuste do juiz sobre o conjunto dev infla a nota dev enquanto a de teste cai; recomenda conjunto de teste retido usado só no final — [Hamel Husain](https://hamel.dev/blog/posts/evals-faq/)
- A METR mostra, para a avaliação em si, que o grader automático superestima a aceitação real em dezenas de pontos, o que implica que um laço de autoaperfeiçoamento guiado só por testes automáticos otimiza um alvo enviesado — [METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)

### Inferences
- Os melhores sistemas combinam: (1) mudança pequena e incremental (ACE, arquivo do DGM); (2) validação empírica em tarefas; (3) arquivo/versão com rollback; (4) isolamento. Isso mapeia bem para o enxame: cada mudança de prompt/habilidade/papel em `.claude/agents/` como um commit separado, avaliado antes e depois, com aprovação do João.
- Para medir o efeito de cada mudança, mudar uma coisa por vez e comparar com a suíte de regressão e com um conjunto retido de tarefas que o processo de evolução nunca vê.
- As memórias de lições (Reflexion, playbook ACE) crescem; sem curadoria (deduplicar, podar, datar) ocorre deriva. ACE justamente propõe atualizações incrementais para evitar reescrita que apaga detalhes.
- Os ganhos de GEPA, ACE e DGM são em benchmarks de otimização conhecidos; não há aqui evidência de que se mantenham fora da distribuição.

### Gaps
- Apêndices H e I do DGM (estudo de caso de alucinação de uso de ferramenta e discussão de segurança) não foram lidos (a página foi truncada); portanto não há aqui exemplos concretos de reward hacking do DGM.
- O corpo do ACE (limitações, custo, dependência de feedback de execução confiável) não foi lido, só o abstract.
- Repositórios GitHub dos métodos e a documentação do DSPy não foram consultados.
- Não foram encontradas nesta rodada fontes específicas sobre retrospectivas automáticas de agentes (post-mortems estruturados) nem sobre regressões silenciosas causadas por evolução de prompt.
- Não foram verificados trabalhos posteriores (2026) sobre agentes autoevolutivos além dos citados.

## Confiabilidade em horizontes longos (acúmulo de erro, checkpoints, retomada, idempotência, parada, agente travado)

### Takeaway
A Anthropic documenta um padrão concreto e simples: lista de funcionalidades em JSON, arquivo de progresso, commits git a cada incremento e verificação ponta a ponta no início de cada sessão. Falhas típicas são tentar tudo de uma vez, declarar vitória cedo e marcar como pronto sem testar.

### Cited Findings
- Padrão de dois papéis (publicado 2025-11-26): um agente inicializador (primeira sessão) cria `init.sh`, `claude-progress.txt` e o commit inicial; agentes de codificação nas sessões seguintes avançam uma funcionalidade por vez e deixam atualizações estruturadas; os dois diferem só no prompt inicial — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- A lista de funcionalidades em JSON (mais de 200 itens no exemplo, todos começando como "falhando") só pode ter o campo `passes` alterado pelo agente; JSON foi escolhido porque o modelo tem menos chance de editá-lo indevidamente do que Markdown — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Git permite reverter mudanças ruins e recuperar um estado funcional; cada sessão começa lendo o arquivo de progresso, o git log e o `init.sh`, e rodando um teste básico ponta a ponta para pegar bugs deixados pela sessão anterior — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Modos de falha observados: tentar construir o app inteiro de uma vez e esgotar o contexto no meio, deixando trabalho pela metade sem documentação; declarar o projeto concluído cedo; marcar funcionalidades como completas sem teste ponta a ponta; perder tempo descobrindo como rodar o app — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Sistema multiagente de pesquisa: agentes são stateful e falhas pequenas se propagam; em vez de reiniciar do zero, o sistema retoma de onde o erro ocorreu, combinando lógica de retry, checkpoints regulares e aviso ao agente quando uma ferramenta está falhando — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Mesmo post: implantações "arco-íris" deslocam o tráfego gradualmente entre versões porque agentes em andamento não podem ser interrompidos por uma atualização — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Anthropic (evals): 0% em muitas tentativas costuma indicar tarefa quebrada; ambiente limpo por tentativa evita estado compartilhado — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- METR: o horizonte de tempo efetivo de um agente cai de cerca de 50 para cerca de 8 minutos quando o critério muda de "passa nos testes" para "mantenedor aceitaria", o que sugere que erros de qualidade se acumulam em tarefas longas se só o teste automático decide — [METR](https://metr.org/notes/2026-03-10-many-swe-bench-passing-prs-would-not-be-merged-into-main/)

### Inferences
- O enxame já tem equivalentes (propostas em `propostas/L-NNN/`, branch por lição); falta conferir se cada ciclo tem arquivo de progresso legível, passos idempotentes (reexecutar `subir` sem duplicar PR) e condição de parada explícita.
- Detecção de agente travado: nenhuma fonte lida define critério; sugestões naturais (mesmo erro repetido N vezes, sem commit novo em T minutos, orçamento de tokens estourado) são inferência minha, não evidência.

### Gaps
- Não foram lidas fontes sobre acúmulo matemático de erro em horizontes longos (por exemplo, curvas de sucesso por duração de tarefa) além da nota da METR.
- Sem fontes primárias sobre idempotência, política de retry com limites e detecção de loops em agentes.
- Não foi lida a documentação de recursos de contexto longo/compactação da Anthropic ou da OpenAI.

## Observabilidade (tracing, custo, latência, métricas operacionais do enxame)

### Takeaway
A fonte primária lida recomenda tracing completo em produção para diagnosticar por que o agente falhou e monitorar padrões de decisão; o custo em tokens é o principal fator de desempenho. Métricas de equipe (tempo de ciclo, retrabalho, latência de decisão humana, falha de CI) não tiveram fonte primária nesta rodada.

### Cited Findings
- Tracing completo de produção mostra por que agentes falham (consultas ruins, fontes ruins, falha de ferramenta); a equipe monitora padrões de decisão e estrutura de interação sem ler o conteúdo das conversas, por privacidade — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Custo: agentes usam cerca de 4 vezes os tokens de um chat e sistemas multiagente cerca de 15 vezes; o uso de tokens sozinho explicou cerca de 80% da variância de desempenho no BrowseComp — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Ler transcrições regularmente é parte da manutenção de evals (para achar graders injustos e tarefas ambíguas) — [Anthropic](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)
- Revisão de 10 a 20 traces atípicos por semana e ciclos de análise de erros a cada 2 a 4 semanas — [Hamel Husain](https://hamel.dev/blog/posts/evals-faq/)
- Medir TPR e TNR do juiz e a taxa de aprovação por modo de falha (em vez de nota composta) mostra o que mudou — [Hamel Husain](https://hamel.dev/blog/posts/evals-faq/)

### Inferences
- Métricas candidatas para o enxame, derivadas das fontes acima e do desenho do repositório (não de uma fonte operacional): taxa de aprovação do João por proposta (a versão local da taxa de merge da METR), diferença entre portão automático e aprovação humana, pass^k de entrega por tipo de tarefa, tokens por proposta, retrabalho (propostas devolvidas), latência de decisão do João, taxa de falha da CI no PR em rascunho.
- Como o gargalo de aprovação é humano, a latência de decisão do João e o tamanho da fila de propostas são limitantes e devem ser visíveis.

### Gaps
- Sem fonte primária sobre métricas de entrega de equipes de agentes (cycle time, rework rate, human decision latency, taxa de falha de CI); as métricas listadas em Inferences são sugestões, não achados. Métricas DORA e guias de LangSmith/OpenTelemetry para GenAI não foram consultados.
- Guias de observabilidade da OpenAI e do Google não lidos.
