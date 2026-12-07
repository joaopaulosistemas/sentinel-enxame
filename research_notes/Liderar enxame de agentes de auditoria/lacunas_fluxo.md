# Lacunas de gestão de fluxo (leituras que faltavam)

Data da pesquisa: 2026-12-06. Todas as páginas abaixo foram lidas via WebFetch (cópia armazenada; datas de recuperação entre 2026-10-19 e 2026-12-06). Resumos de WebFetch são de um modelo pequeno, não texto literal; onde há aspas, vieram do resumo da página.

## 1. Métricas DORA atuais e capacidades de IA do relatório 2025

### Takeaway
O DORA hoje tem cinco métricas em dois grupos (vazão e instabilidade); a "taxa de retrabalho" é "deployment rework rate". O relatório 2025 tem um modelo de 7 capacidades de IA e "Working in small batches" (trabalhar em lotes pequenos) é uma delas.

### Cited Findings
- Vazão (throughput) tem três métricas. Change lead time: "tempo para uma mudança ir de commitada no controle de versão até implantada em produção". — [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/)
- Deployment frequency: número de deploys num período ou tempo entre deploys. — [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/)
- Failed deployment recovery time: tempo para se recuperar de um deploy que falha e exige intervenção imediata. — [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/)
- Instabilidade tem duas métricas. Change fail rate: razão de deploys que exigem intervenção imediata após o deploy. — [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/)
- Deployment rework rate (taxa de retrabalho): razão de deploys não planejados que acontecem em consequência de um incidente em produção. — [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/)
- A página diz que o modelo passou de quatro chaves para as cinco atuais, e que a troca de MTTR por Failed Deployment Recovery Time reflete mudanças na pesquisa. — [dora.dev/guides/dora-metrics](https://dora.dev/guides/dora-metrics/)
- Modelo de capacidades de IA do DORA 2025, sete itens: (1) Clear and communicated AI stance; (2) Healthy data ecosystems; (3) AI-accessible internal data; (4) Strong version control practices; (5) Working in small batches; (6) User-centric focus; (7) Quality internal platforms. — [Relatório DORA 2025 (PDF)](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf); lista confirmada em [Google Cloud blog, AI capabilities model](https://cloud.google.com/blog/products/ai-machine-learning/introducing-doras-inaugural-ai-capabilities-model)
- "Working in small batches": equipes assim commitam menos linhas por mudança, juntam menos mudanças por release e levam menos tempo por tarefa. — [Relatório DORA 2025 (PDF)](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)
- Segundo o relatório (resumo, "alta certeza"): lotes pequenos amplificam o efeito positivo da IA no desempenho do produto e transformam o efeito neutro da IA no atrito em redução de atrito. O benefício da IA na efetividade individual fica levemente menor nessas equipes, o que os autores consideram aceitável. O relatório recomenda impor a disciplina de lotes pequenos. — [Relatório DORA 2025 (PDF)](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)
- Version control forte (frequent commits e uso de rollback) é descrito como "rede de segurança psicológica". — [Relatório DORA 2025 (PDF)](https://services.google.com/fh/files/misc/2025_state_of_ai_assisted_software_development.pdf)

### Inferences
- Para o enxame: a taxa de retrabalho do DORA é medida em deploys; a análoga para propostas seria a fração de propostas que voltam do João ou da CI com correção. Isso é adaptação minha, não definição do DORA.
- Lotes pequenos têm respaldo direto do DORA 2025 como capacidade que amplifica ganhos de IA, o que sustenta limitar o tamanho das propostas por L-NNN.

### Gaps
- Li só o trecho do PDF de 100000 a 200000 caracteres (resumo); não li os números de efeito nem a metodologia estatística, e não li o restante (200000 a 304664).
- A página dora.dev não traz limiares de desempenho (elite/alto etc.); não afirmo nenhum.

## 2. Lei de Little e Teoria das Restrições

### Takeaway
Little: L = λW, válida para sistema estacionário, sem depender das distribuições de chegada e serviço. TOC: a vazão do sistema é limitada pela restrição; cinco passos de foco. Aplicação à fila de aprovação do João é inferência.

### Cited Findings
- Lei de Little: L = λW, em que L é o número médio de itens no sistema, λ a taxa média efetiva de chegada e W o tempo médio no sistema. — [Wikipedia, Little's law](https://en.wikipedia.org/wiki/Little%27s_law)
- Requisitos: sistema estacionário e ergódico; a relação independe da distribuição de chegada, da distribuição de serviço e da ordem de atendimento. — [Wikipedia, Little's law](https://en.wikipedia.org/wiki/Little%27s_law)
- Exemplo de software na página: tempo médio de resposta = número médio no sistema / vazão média. — [Wikipedia, Little's law](https://en.wikipedia.org/wiki/Little%27s_law)
- Métricas de fluxo do Kanban Guide: WIP (itens iniciados e não terminados), Throughput (itens concluídos por unidade de tempo, contagem exata), Work Item Age (tempo desde o início até hoje), Cycle Time (tempo do início ao fim). — [Kanban Guide](https://kanbanguides.org/english/)
- O Kanban Guide (página lida) não menciona a Lei de Little nem dá fórmula relacionando WIP, throughput e cycle time; diz apenas que o Kanban se apoia em teoria de filas. — [Kanban Guide](https://kanbanguides.org/english/)
- TOC, cinco passos: (1) identificar a restrição; (2) decidir como explorá-la; (3) subordinar todo o resto a essa decisão; (4) elevar a restrição; (5) se a restrição foi quebrada, voltar ao passo 1 sem deixar a inércia criar uma restrição. — [Wikipedia, Theory of constraints](https://en.wikipedia.org/wiki/Theory_of_constraints)
- Princípio: a vazão do sistema é limitada por ao menos uma restrição; aumentar a vazão exige aumentar o fluxo pela restrição. — [Wikipedia, Theory of constraints](https://en.wikipedia.org/wiki/Theory_of_constraints)
- Drum-buffer-rope: drum = ritmo da restrição; buffer = estoque de tempo antes da restrição para ela nunca ficar sem trabalho; rope = mecanismo de liberação de trabalho, liberando ordens um tempo de buffer antes de serem devidas na restrição. — [Wikipedia, Theory of constraints](https://en.wikipedia.org/wiki/Theory_of_constraints)

### Inferences
- Aplicação à fila (inferência minha): L = fila de propostas aguardando o João, λ = propostas entregues por dia, W = espera média até veredito. Se o enxame entrega λ maior que a taxa de revisão do João, a fila cresce sem limite e a fórmula (que exige estacionariedade) deixa de valer. Com W-alvo e λ conhecidos, o teto de WIP em revisão é L = λ·W.
- O João é a restrição por desenho (único aprovador). Mapeando os passos: explorar = nunca deixá-lo ocioso nem gastar tempo dele com proposta que falha nos portões da Cabeça; subordinar = o enxame produz no ritmo da revisão (rope = limite de WIP/propostas abertas); elevar = lotes menores, critérios de aceite verificáveis, resumo padronizado.
- A tradução de "buffer" para uma fila curta mas nunca vazia de propostas prontas é adaptação minha.

### Gaps
- Fontes lidas são Wikipedia (secundárias). Não li o artigo original de Little (1961) nem Goldratt, *A Meta*; fórmulas são padrão, mas sem fonte primária lida.
- Não achei fonte lida que aplique Little a filas de code review especificamente.

## 3. Merge queue, trunk-based development, PRs empilhados

### Takeaway
Merge queue evita que mudanças individualmente verdes quebrem a base ao testar cada PR sobre a base mais as PRs à frente. TBD reduz conflito por branches curtos e integração diária. PRs empilhados tratam dependência entre PRs. Nenhum dispensa o aprovador humano, e merge queue exige o merge no repositório do Sentinel, que é só do João.

### Cited Findings
- Merge queue: mantém uma branch ocupada sem quebrar quando muitos PRs entram por dia, automatizando merges e garantindo que mudanças incompatíveis não entrem, sem exigir que cada autor atualize a branch e espere os checks de novo. — [GitHub Docs, merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- PRs na fila formam branches temporárias `merge_group`, cada uma com a base mais as mudanças dos PRs à frente; checks rodam nelas e o merge é FIFO após os checks obrigatórios passarem. — [GitHub Docs, merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- Prefixo das branches temporárias: `gh-readonly-queue/{base_branch}`; Actions precisa do gatilho `merge_group`. — [GitHub Docs, merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- PR que falha nos checks ou conflita com a base sai da fila e a fila reconstrói os grupos restantes sem ele. — [GitHub Docs, merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- Build concurrency (1 a 100) limita builds de CI simultâneos e afeta a velocidade da fila. — [GitHub Docs, merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue)
- TBD: branches só se forem curtas, com mudança vinda de uma única estação de trabalho; para mudanças maiores, feature flags e branch by abstraction. — [trunkbaseddevelopment.com](https://trunkbaseddevelopment.com/)
- TBD ajuda a "evitar o merge hell", atribuído à ausência de branches de desenvolvimento longos; a página não discute conflitos diretamente. — [trunkbaseddevelopment.com](https://trunkbaseddevelopment.com/)
- TBD recomenda "eager and continuous code review" das contribuições em branches curtos, e o requisito de CI de que todos commitam no trunk ao menos uma vez a cada 24 horas. — [trunkbaseddevelopment.com](https://trunkbaseddevelopment.com/)
- PRs empilhados: o PR de baixo mira o trunk e cada PR acima mira o branch abaixo; cada PR mostra só o diff da sua camada. A página cita como problemas resolvidos o rebase tedioso, regras de CI só no PR de baixo e revisões que perdem contexto. — [GitHub Docs, about stacked PRs](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)
- Rebase em cascata no servidor ou via extensão `gh stack`; quando o PR de baixo é mergeado, os demais são rebaseados. Os PRs "devem ser mergeados de baixo para cima". Todos os branches no mesmo repositório (sem stacks entre forks). Descritos como "merge-queue aware", sem detalhe. — [GitHub Docs, about stacked PRs](https://docs.github.com/en/pull-requests/get-started/about-stacked-prs)

### Inferences
- Paralelismo entre propostas L-NNN independentes: a merge queue resolveria conflito semântico entre elas, mas só roda após o João aprovar e mergear, então é um mecanismo do lado dele, não do enxame. No fluxo atual (propostas em `propostas/L-NNN/` com patch), o conflito aparece quando o João aplica a segunda; vale o enxame rebasear a proposta sobre a main atual antes de entregar (inferência minha).
- Para dependência entre propostas, PRs empilhados são o mecanismo documentado, mas exigem ordem de revisão de baixo para cima, o que cria acoplamento na fila do aprovador único. Mitigar: evitar dependência, preferindo propostas independentes.
- O recurso de PRs empilhados é recente na documentação (recuperação em 2026-10-26); disponibilidade em todos os planos não foi verificada.

### Gaps
- Não li documentação sobre como merge queue trata PRs empilhados em detalhe (a página só diz "merge-queue aware").
- Não li as páginas de trunkbaseddevelopment.com específicas sobre code review e branches curtos (só a home).
- Não verifiquei se merge queue está disponível para o plano/tipo de repositório do Sentinel.

## 4. Estudos empíricos de tamanho de PR e tempo de revisão

### Takeaway
Evidência mista: Cisco/SmartBear recomenda revisões de 200 a 400 LOC; Microsoft acha menos comentários úteis em revisões grandes (20+ arquivos); um estudo grande em GitHub/Gerrit/Phabricator acha só correlação fraca entre tamanho e tempo até merge.

### Cited Findings
- SmartBear/Cisco: revisar no máximo 200 a 400 LOC por vez; acima de 400 a capacidade de achar defeitos diminui. — [SmartBear, best practices](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/)
- Densidade de defeitos cai bastante quando a revisão passa de 500 LOC por hora; desempenho cai depois de cerca de 60 minutos de sessão. — [SmartBear, best practices](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/)
- Uma revisão de 200 a 400 LOC em 60 a 90 minutos deveria achar 70 a 90% dos defeitos; revisão leve leva menos de 20% do tempo da formal e acha tantos bugs quanto ela; inspeção formal teve média de nove horas por 200 LOC. — [SmartBear, best practices](https://smartbear.com/learn/code-review/best-practices-for-peer-code-review/)
- Microsoft (Bosu et al.): utilidade da revisão correlaciona negativamente com o tamanho; a queda só fica notável com 20 ou mais arquivos alterados. A utilidade foi julgada pelo autor da mudança. — [Microsoft Research, Characteristics of Useful Code Reviews (PDF)](https://microsoft.com/en-us/research/wp-content/uploads/2015/05/PID3556473.pdf)
- Estudo em 100 projetos GitHub (826.259 PRs após limpeza; replicado em 401.790 revisões Gerrit/Phabricator): correlação fraca entre tamanho e tempo até merge (r_s = 0,26, p < 0,001); os autores afirmam não observar relação forte, e é correlação, não causalidade. — [ar5iv 2203.05045, "Do Small Code Changes Merge Faster?"](https://ar5iv.arxiv.org/html/2203.05045)
- Google (Sadowski et al., ICSE-SEIP 2018): 12 entrevistas, survey com 44 respondentes e análise de logs de 9 milhões de mudanças revisadas. — [Google Research](https://research.google/pubs/modern-code-review-a-case-study-at-google/)

### Inferences
- A evidência não sustenta "PR pequeno = merge rápido" no tempo de calendário; sustenta "PR pequeno = revisão de melhor qualidade". Para um único revisor humano, o limite de 200 a 400 LOC e 60 minutos do SmartBear é um critério de tamanho plausível, mas vem de um estudo de fornecedor numa equipe da Cisco.
- Esses números descrevem revisores humanos em times; não há evidência lida sobre código gerado por agentes.

### Gaps
- Não li o PDF do Google; números de tamanho de mudança e latência (que citei de memória como existentes) não estão confirmados e não os incluo.
- A página SmartBear não deu o tamanho da amostra do estudo Cisco nem ano; sem metodologia independente. O PDF Microsoft foi lido só por resumo, sem tamanho de amostra.

## 5. Priorização (WSJF, RICE) e critérios de aceite verificáveis

### Takeaway
WSJF = custo de atraso relativo / duração (tamanho) relativa; RICE = (Alcance × Impacto × Confiança) / Esforço. Given/When/Then dá cenários verificáveis e a Definição de Pronto (Scrum) é a descrição formal do estado do Incremento com as medidas de qualidade.

### Cited Findings
- WSJF: "custo de atraso relativo dividido pela duração relativa do trabalho". Componentes de custo de atraso na página: valor para usuário/negócio, criticidade de tempo e redução de risco/habilitação de oportunidade; detalhes completos atrás de login. — [SAFe, WSJF](https://framework.scaledagile.com/wsjf/)
- RICE: Alcance (pessoas afetadas num período), Impacto (3 massivo, 2 alto, 1 médio, 0,5 baixo, 0,25 mínimo), Confiança (100% alta, 80% média, 50% baixa), Esforço (pessoas-mês); o esforço divide o impacto total. — [Intercom, RICE](https://www.intercom.com/_md/blog/rice-simple-prioritization-for-product-managers.md)
- Given/When/Then: Given = estado inicial, When = comportamento especificado, Then = mudanças esperadas; vem do BDD (Daniel Terhorst-North e Chris Matts) e reformula o teste de quatro fases (Setup, Exercise, Verify, Teardown). — [Martin Fowler, GivenWhenThen](https://martinfowler.com/bliki/GivenWhenThen.html)
- Definição de Pronto (Scrum Guide): "descrição formal do estado do Incremento quando atende às medidas de qualidade exigidas para o produto"; o trabalho só conta como parte do Incremento se atender a ela. — [Scrum Guide](https://scrumguides.org/scrum-guide.html)

### Inferences
- A página do SAFe lida diz "quatro" entradas mas lista três; a fórmula padrão é (valor + criticidade + redução de risco) / tamanho, o que não confirmo na página lida.
- Aplicação ao enxame (inferência minha): critério de aceite por L-NNN em Given/When/Then que corresponda a um teste em `tests/`, e a Definição de Pronto igual aos portões da Cabeça (testes passando, só biblioteca padrão, patch e métricas presentes). Tamanho no WSJF pode ser o LOC do patch.

### Gaps
- Fowler não usa o termo "acceptance criteria"; a ligação com critérios de aceite é minha.
- RICE: a fórmula está em imagem na página do Intercom; (R × I × C) / E é a forma padrão, mas o texto lido só confirma que esforço divide o impacto total.
- Não li fonte sobre Definição de Pronto específica para agentes de IA.
