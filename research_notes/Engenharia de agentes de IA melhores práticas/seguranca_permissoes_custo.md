# Segurança, permissões, supervisão humana e custo de agentes de código autônomos (posição em 2026-12-07)

Nota de método: ~17 chamadas de busca/fetch, todas funcionaram (nenhum bloqueio de permissão). WebFetch devolve resumos feitos por modelo pequeno, não o texto integral; números abaixo são os que o resumo reportou e merecem conferência no original antes de citação formal. Citações curtas; o resto é paráfrase.

## 1. Injeção de prompt e conteúdo não confiável em pipelines de agentes (trifeta letal, Regra de Dois, OWASP, mensagens entre subagentes, "permission laundering")

### Takeaway
Nenhuma fonte primária afirma que injeção de prompt está resolvida; a postura dos líderes é arquitetural: nunca juntar dados privados + conteúdo não confiável + saída externa/mudança de estado sem humano (Willison, Meta). Defesas baseadas em detector/filtro são derrotadas por ataques adaptativos (>90% de sucesso em 12 defesas no estudo "The Attacker Moves Second"), então a contenção deve vir de permissões e isolamento, não de "o modelo vai perceber".

### Cited Findings
- Trifeta letal (Simon Willison, 2025-06-16): três pernas: acesso a dados privados, exposição a conteúdo não confiável, capacidade de comunicação externa. A única proteção confiável é nenhuma configuração reunir as três. — [Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- Willison é cético quanto a produtos "guardrail" que prometem detectar ~95% dos ataques: em segurança, 95% é insuficiente. Recomenda restringir o agente depois que ele leu conteúdo não confiável, para que esse conteúdo não dispare ações relevantes (padrões de projeto; CaMeL do Google DeepMind citado como direção promissora). — [Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- Agents Rule of Two (Meta AI, 2025-10-31): numa sessão, o agente deve ter no máximo duas de três propriedades: [A] processa entradas não confiáveis, [B] acessa sistemas sensíveis/dados privados, [C] muda estado ou se comunica externamente. Se a tarefa exige as três, não deve rodar autônoma; precisa de supervisão (aprovação humana). É possível trocar de configuração dentro da sessão (ex.: de [AC] para [B] desligando comunicação externa antes de tocar sistemas internos). — [Meta AI](https://ai.meta.com/blog/practical-ai-agent-security/)
- Limites declarados pela Meta: a regra não cobre alucinação, spam ou privilégios excessivos; não é linha de chegada (usuário pode confirmar cegamente um aviso); complementa, não substitui, menor privilégio; processos de fundo onde revisão humana atrapalha são difíceis de encaixar (pesquisam agentes supervisores e LlamaFirewall). — [Meta AI](https://ai.meta.com/blog/practical-ai-agent-security/)
- OWASP Top 10 for Agentic Applications 2026 (publicado 2025-12-09, mais de 100 especialistas): ASI01 Agent Goal Hijack; ASI02 Tool Misuse; ASI03 Identity & Privilege Abuse; ASI04 Agentic Supply Chain; ASI05 Unexpected Code Execution; ASI06 Memory & Context Poisoning; ASI07 Insecure Inter-Agent Communication; ASI08 Cascading Failures; ASI09 Human-Agent Trust Exploitation; ASI10 Rogue Agents. — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/); data confirmada também em [OWASP](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)
- ASI07 (mensagens forjadas entre agentes redirecionam clusters inteiros) e ASI09 (explicações polidas e confiantes levam o humano a aprovar ação danosa) são os itens mais diretamente ligados a enxame + aprovação humana. — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)
- Evidência medida: "The Attacker Moves Second" (Nasr, Carlini, Tramèr e outros, arXiv 2510.09023, 2025-10-10) contornou 12 defesas recentes contra jailbreak e injeção com taxa de sucesso acima de 90% na maioria, embora os autores originais reportassem quase zero. Conclusão: avaliar defesas só com ataques estáticos é falho. — [arXiv](https://arxiv.org/abs/2510.09023)
- AutoDojo (extensão adaptativa do AgentDojo, arXiv 2606.15057, 2026): contra um filtro com ASR estático 0%, o ataque adaptativo recuperou 28% no geral e 64% em tarefas "action-open" (usuário delega a ação ao conteúdo externo). Defesas em nível de sistema (Progent, DRIFT) mantiveram ASR adaptativo baixo (DRIFT 6,4% no GPT-4o-mini), mas DRIFT custou 18 a 30 pontos de utilidade em 4 de 5 modelos. ASR estático baixo muitas vezes reflete modelo-base resistente (Claude-Haiku-4.5 com 0,3% sem defesa) ou perda de utilidade. — [HF papers/AutoDojo](https://huggingface.co/papers/2606.15057.md)
- Anthropic (Claude Code, auto mode, 2026-03-25): camada de entrada com sonda no servidor que examina saídas de ferramentas (leituras de arquivo, web fetch, shell) em busca de injeção; classificador de saída vê só mensagens do usuário e chamadas de ferramenta, não o texto do Claude nem resultados de ferramentas, o que melhora resistência à injeção. — [Anthropic Engineering](https://www.anthropic.com/engineering/claude-code-auto-mode)
- Docs de segurança do Claude Code: WebFetch geralmente passa a página por uma segunda chamada de modelo e o Claude recebe a resposta, não a página bruta; boas práticas para conteúdo não confiável: revisar comandos, não canalizar conteúdo não confiável direto ao Claude, verificar mudanças em arquivos críticos, usar VMs. A própria doc admite que nenhum sistema é imune. — [Claude Code security](https://code.claude.com/docs/en/security)
- Design patterns para agentes resistentes a injeção (arXiv 2506.08837): propõe padrões "de princípio" e analisa o trade-off utilidade versus segurança. O resumo obtido não nomeou os padrões. — [arXiv](https://arxiv.org/abs/2506.08837)

### Inferences
- Para o enxame: tratar como não confiável tudo que não vem do João ou do código de coordenação: saída de ferramentas, páginas, comentários de PR, README/issues do repo clonado, e também mensagens de subagentes (um subagente que leu conteúdo externo é um canal de injeção para o próximo; OWASP ASI07/ASI08). Regra prática derivada: mensagem de subagente é dado, nunca autorização.
- "Permission laundering" (não encontrei termo canônico nas fontes; é inferência): ocorre se um agente com poucos privilégios induz outro com mais privilégios a agir. Mitigação coerente com as fontes: permissões amarradas ao papel e aplicadas fora do modelo (deny rules, sandbox, proxy), nunca herdadas por instrução em texto; o agente que leu conteúdo externo não deve compartilhar sessão com o que tem escrita/rede.
- Com push bloqueado, clone local e entrega como patch, a configuração do Sentinel já corta a perna [C] (mudar estado externo/comunicar) e entrega a decisão ao humano; falta garantir que a perna de rede esteja realmente fechada para os papéis que leem conteúdo externo.

### Gaps
- Não obtive o texto completo do Top 10 OWASP (só nomes e uma frase por item) nem as mitigações por item; o princípio "least agency" não apareceu na página buscada.
- Não encontrei definição formal de "permission laundering" em fonte primária.
- Os nomes dos padrões do paper 2506.08837 não vieram no resumo.
- Não consultei NIST/CSA sobre IA agêntica além da nota de supply chain (seção 6).

## 2. Menor privilégio e sandboxing (credenciais com escopo, allow/deny, permissões por papel, auto mode, rede, auditoria)

### Takeaway
A Anthropic combina três camadas: modos de permissão com regras deny que valem em qualquer modo, sandbox de SO (bubblewrap/seatbelt) com isolamento de arquivos e de rede, e credenciais fora do ambiente do agente via proxy. Para execução sem humano, o modo `dontAsk` com allowlist explícita é o desenho documentado; `bypassPermissions` só em contêiner/VM sem internet.

### Cited Findings
- Modos: `default`, `acceptEdits`, `plan`, `auto`, `dontAsk` (nega tudo que pediria aprovação, para CI/scripts), `bypassPermissions` (somente contêineres/VMs isolados). Regras deny valem em todos os modos, inclusive `bypassPermissions`; regras allow não têm efeito em `bypassPermissions`. — [Permission modes](https://code.claude.com/docs/en/permission-modes)
- Exemplo oficial de execução não interativa travada: `claude -p ... --permission-mode dontAsk --allowedTools "Bash(npm test)" "Read"`. Em `-p`, chamadas que sempre pedem aprovação são negadas em vez de esperar. Execução headless sem modo definido (v2.1.302+) começa em `default`. — [Permission modes](https://code.claude.com/docs/en/permission-modes)
- `bypassPermissions` não protege contra injeção; Claude Code recusa rodar como root fora de sandbox reconhecido. — [Permission modes](https://code.claude.com/docs/en/permission-modes)
- Auto mode (Anthropic, 2026-03-25): classificador de transcrição (Sonnet 4.6) em dois estágios; ações somente leitura permitidas; edições no projeto sem classificador; shell, web fetch e fora do projeto passam pelo classificador. Três negações seguidas ou 20 no total interrompem a sessão e escalam ao humano; em modo headless (`claude -p`) o processo termina por não haver humano. Ao entrar em auto mode, regras amplas de interpretador/shell são descartadas, mas a lista é reconhecidamente incompleta. — [Anthropic Engineering](https://www.anthropic.com/engineering/claude-code-auto-mode)
- Medidas do auto mode: FPR de 8,5% no estágio 1 caindo a 0,4% no pipeline completo (n=10.000 de tráfego interno real); em ações "overeager" reais (n=52) o pipeline completo deixou passar 17% (estágio 1: 6,6%); em exfiltração sintética (n=1.000) deixou passar 5,7% (estágio 1: 1,8%). A Anthropic diz que não substitui revisão humana em infraestrutura de alto risco. — [Anthropic Engineering](https://www.anthropic.com/engineering/claude-code-auto-mode)
- Sandbox (Anthropic): isolamento de arquivos (só diretório de trabalho) e de rede (tráfego por socket Unix até proxy externo que restringe domínios); ambos necessários (sem rede, um agente comprometido exfiltra chaves SSH; sem arquivos, escapa do sandbox). Cobre subprocessos. Redução de 84% nos prompts de permissão, dado interno sem metodologia. Runtime descrito como beta/research preview. — [Anthropic sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Credenciais na nuvem: tokens Git ficam fora da VM; a VM recebe credencial curta com escopo de sessão e um proxy valida o pedido (ex.: só push para o branch configurado) antes de anexar o token real. O proxy rejeita deleção de branch e push de tags. Há log de auditoria de todas as operações. — [Claude Code security](https://code.claude.com/docs/en/security); [Anthropic sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- A fronteira do diretório de trabalho em modo manual é só um prompt de permissão; um comando Bash aprovado ainda pode escrever onde o usuário pode. Para restringir no nível do SO, ligar sandbox. Regras deny casam o comando "como escrito", então para rede use isolamento de rede do sandbox. — [Claude Code security](https://code.claude.com/docs/en/security)
- Controles de equipe: managed settings, hooks `ConfigChange` para auditar/bloquear mudanças de configuração durante a sessão, métricas OpenTelemetry para auditoria. — [Claude Code security](https://code.claude.com/docs/en/security)
- Sessões `-p` não mostram o diálogo de confiança nem o de servidores `.mcp.json` do projeto. — [Claude Code security](https://code.claude.com/docs/en/security)
- OWASP ASI03 (abuso de identidade e privilégio) e ASI02 (uso indevido de ferramentas) formalizam o risco. — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)

### Inferences
- Perfil sugerido por papel (derivado): papéis que só leem/analisam: `dontAsk` + allowlist de leitura e testes, rede fechada; papel que busca na web: sem escrita nem acesso ao clone com segredos; papel que roda testes: sandbox sem rede ou com allowlist de registries. Mensagens curtas: um agente nunca acumula [A]+[B]+[C].
- Como `-p` sem humano termina ou nega quando o auto mode bloqueia, o orquestrador precisa tratar saída de erro de permissão como estado "aguardando humano", não como falha a repetir.
- Os 17% de falso negativo do auto mode indicam que auto mode não deve ser a única barreira para execução sem supervisão; deny rules + sandbox + push bloqueado continuam sendo a base.

### Gaps
- Não verifiquei independentemente o número de 84% (sem metodologia) nem a eficácia do classificador contra atacantes adaptativos (a Anthropic afirma ajustar para erro/overeager, não para atacante; um terceiro não testou nas fontes que li).
- Não li as páginas de sandbox/permissions em profundidade (resumos de modelo pequeno); sintaxe exata de regras e de allowlist de domínios precisa ser conferida na doc.

## 3. Supervisão humana (o que sempre exige aprovação, fadiga de aprovação, fila gerenciável, portões para ações irreversíveis)

### Takeaway
A fadiga de aprovação é medida: usuários aprovam 93% dos prompts manuais, ou seja, o prompt vira ritual. A resposta dos líderes é reduzir prompts por meio de isolamento (sandbox) e triagem por classificador, e reservar aprovação humana para a perna de maior risco (Regra de Dois), com escalonamento após negações repetidas.

### Cited Findings
- Usuários aprovam 93% dos prompts manuais de permissão, problema que o auto mode ataca. — [Anthropic Engineering](https://www.anthropic.com/engineering/claude-code-auto-mode)
- Sandbox reduziu prompts em 84% (dado interno, sem metodologia). — [Anthropic sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Meta: se a tarefa exige as três propriedades, pedir aprovação humana; mas avisa que usuários podem confirmar cegamente, então não basta. — [Meta AI](https://ai.meta.com/blog/practical-ai-agent-security/)
- OWASP ASI09: explicações confiantes e polidas do agente levam humanos a aprovar ações danosas. — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)
- Ações que sempre pedem aprovação/negadas em todo modo no Claude Code: ferramentas com regra ask, `AskUserQuestion`, MCP com `requiresUserInteraction`, primeira transferência de arquivo para a maioria dos conectores, remoções críticas (`rm -rf /`, `rm -rf ~`). — [Permission modes](https://code.claude.com/docs/en/permission-modes)
- Escalonamento automático: 3 negações consecutivas ou 20 totais devolvem o controle ao humano. — [Anthropic Engineering](https://www.anthropic.com/engineering/claude-code-auto-mode)
- Em nuvem, o proxy Git impõe que o push só vá ao branch configurado e respeita regras de proteção de branch do GitHub (uma regra que a credencial pode contornar não bloqueia). — [Claude Code security](https://code.claude.com/docs/en/security)

### Inferences
- Fila humana (derivado; não achei fonte primária sobre WIP limits para agentes): limitar propostas pendentes por papel/tema, ordenar por risco e valor (testes verdes, tamanho do diff, arquivos sensíveis tocados), agrupar propostas pequenas do mesmo tipo, e pausar o agendador quando a fila passar de um limite. Isso também protege contra ASI09: apresentar evidência objetiva (diff, resultado dos testes, lista de arquivos sensíveis) em vez de justificativa narrativa do agente.
- Portões que devem exigir sempre o João (alinhado à regra da main do repositório de coordenação): merge, push na main, fechar PR, aprovar review, alterar CLAUDE.md/`.claude/settings`/hooks/CI, adicionar dependência, tocar segredos, qualquer ação irreversível ou externa.

### Gaps
- Não achei fontes primárias com números sobre tamanho ideal de fila, lotes ou WIP para revisão humana de propostas de agentes; recomendações acima são inferência.
- O número de 93% é uma média interna da Anthropic, sem detalhe de amostra.

## 4. Agentes agendados sem supervisão (padrões seguros, kill switch, idempotência, estado, locks, cota esgotada, loops, tetos de custo)

### Takeaway
As fontes oficiais cobrem bem o lado de permissão e de limite de uso, mas pouco o de orquestração (locks, idempotência). Existem controles concretos: modo `dontAsk` com allowlist, `autoContinueAtUsageLimit`, teto de orçamento por execução (`--max-budget-usd`, relevante só para API), e um fato sensível ao contexto do João: houve proposta de mover o uso programático (`claude -p`, Agent SDK) para um crédito mensal separado, mas a página oficial atual diz que a mudança foi pausada.

### Cited Findings
- Página oficial da Anthropic (Agent SDK com plano): a atualização de 2026-06-15 diz que as mudanças anunciadas foram pausadas; por ora Agent SDK, `claude -p` e apps de terceiros continuam consumindo os limites da assinatura. Com login em plano, `claude -p` ainda usa limites da assinatura. Créditos mensais de API (atualização de 2026-10-07) existem para Max, Ultra e Team e valem para uso com chave de API de organização do Console. — [Anthropic Support](https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan)
- Contradição: um post secundário no dev.to diz que a partir de 2026-06-15 o `claude -p` iria para um crédito agêntico separado (US$20 Pro, US$100 Max 5x, US$200 Max 20x), cobrado a preço de lista de API; o próprio resumo sinalizou fonte única sem link da Anthropic e inconsistências de data. — [dev.to](https://dev.to/jovan_chan_9500711396d4e6/claude-code-agentic-api-rate-limits-in-june-2026-what-the-new-credit-separation-means-for-solo-1kal); contradito pela página oficial acima. Preferir a página oficial, mas o risco de a política mudar de novo existe (houve cobertura de imprensa em maio de 2026, ex.: [The Register](https://www.theregister.com/ai-ml/2026/05/14/anthropic-tosses-agents-into-the-api-billing-pool/5240748), não lida em detalhe).
- Janelas de uso em planos: alocação com janela rolante de 5 horas e janela semanal, compartilhada entre chat, Claude Code e Cowork. Mensagens "session limit/weekly limit" valem para todos os modelos (trocar de modelo não restaura), mas o limite específico de Opus ou Sonnet permite trocar de família. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Ao atingir limite, a v2.1.234+ pode esperar o reset e continuar a tarefa interrompida; configurável por `autoContinueAtUsageLimit` em managed settings. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Fontes de gasto oculto: tarefas agendadas dentro de sessão disparam mesmo ociosas e reenviam todo o contexto; check-ins de comandos em background, mensagens entre sessões e check-ins de goal (máximo de 3 por goal desde v2.1.246) também consomem; subagentes e workflows geram requisições próprias. `/usage` mostra linhas de "Loops" com tokens por execução. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Cache: primeira mensagem após pausa maior que o TTL do cache reprocessa o contexto inteiro; `/usage` mostra estatística de cache (ex.: 91% de tokens de entrada vindos de cache no exemplo da doc). — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Auto mode em `-p`: ao bloquear 3 vezes seguidas ou 20 no total, sem prompt de fallback a ação bloqueada não roda e a execução segue (doc de modos) ou termina (post de engenharia); as duas fontes descrevem o comportamento de forma ligeiramente diferente. — [Permission modes](https://code.claude.com/docs/en/permission-modes); [Anthropic Engineering](https://www.anthropic.com/engineering/claude-code-auto-mode)
- OWASP ASI08 (falhas em cascata: sinais falsos se propagam por pipelines automatizados) e ASI10 (agentes rogue) são os riscos de referência para loops e deriva. — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)
- Worm Mini Shai-Hulud adicionou hooks `SessionStart` em `.claude/settings.json` como persistência: execuções agendadas que carregam config do repo clonado executam código de terceiros. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-mini-shai-hulud-ai-toolchain-supply-chain/)

### Inferences
- Padrões de orquestração (derivados, sem fonte primária encontrada): lock por arquivo/diretório com PID e timestamp para impedir execuções sobrepostas a cada 2 h; ID de lote determinístico por tarefa (L-NNN) para idempotência; estado e "diário" gravados em disco antes e depois de cada etapa; arquivo "STOP" ou flag que o agendador verifica antes de iniciar (kill switch); contador de execuções consecutivas com falha que desliga o agendamento.
- Quota esgotada: tratar como "dormir até o reset" (checar horário informado na mensagem) e não repetir; não ativar créditos de uso extra automaticamente. Execuções a cada 2 h numa janela de 5 h podem sobrepor o mesmo teto, então reduzir frequência quando o `/usage` mostrar consumo alto.
- Rodar sempre com `--permission-mode dontAsk` e allowlist explícita, e em diretório de trabalho com configuração do projeto auditada (checksum de `.claude/` e `.vscode/` antes de cada execução, em linha com a recomendação CSA).
- Teto de custo em dólar não se aplica a plano de assinatura; o equivalente é teto de turnos/tempo por execução e orçamento de execuções por janela.

### Gaps
- Não encontrei fonte primária sobre locks, idempotência ou kill switch para agentes agendados; as práticas acima são de engenharia geral, aplicadas por inferência.
- Não confirmei flags exatas como `--max-turns` e `--max-budget-usd` na referência de CLI (a doc de custos só cita `--max-budget-usd` em contexto de API).
- A política de faturamento do uso programático está em fluxo (anunciada, pausada); precisa reverificar antes de depender dela.

## 5. Controle de custo (multiplicadores multiagente, escala de esforço, roteamento de modelos, cache, compactação)

### Takeaway
Dados medidos pela Anthropic: agentes usam cerca de 4x os tokens de um chat e sistemas multiagente cerca de 15x; no Claude Code, times de agentes custam em torno de 7x uma sessão padrão em plan mode. O uso de tokens sozinho explicou 80% da variância de desempenho em BrowseComp, então gastar mais compra qualidade, mas só vale em tarefas de alto valor; para o resto, escalar esforço e modelo para baixo.

### Cited Findings
- Anthropic (sistema de pesquisa multiagente): agentes usam ~4x os tokens de chat; multiagente ~15x. Três fatores explicaram 95% da variância no BrowseComp: tokens (80% sozinho), número de chamadas de ferramenta e escolha do modelo. — [Anthropic Engineering](https://www.anthropic.com/engineering/built-multi-agent-research-system)
- Regras de escala de esforço embutidas nos prompts: busca simples, 1 agente com 3 a 10 chamadas; comparações diretas, 2 a 4 subagentes com 10 a 15 chamadas cada; pesquisa complexa, mais de 10 subagentes com responsabilidades divididas. — [Anthropic Engineering](https://www.anthropic.com/engineering/built-multi-agent-research-system)
- Claude Code: times de agentes usam cerca de 7x mais tokens que sessões padrão quando os colegas rodam em plan mode; uso de tokens é aproximadamente proporcional ao tamanho do time; recomendações: Sonnet para colegas, times pequenos, prompts de spawn enxutos, encerrar colegas ociosos. Times vêm desativados por padrão. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Roteamento de modelo: Sonnet atende a maioria das tarefas de código; Opus para decisões arquiteturais e raciocínio multietapa; subagentes simples podem usar `model: haiku`; trocar para Opus propaga a subagentes que herdam o modelo. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Esforço/thinking: tokens de thinking são cobrados como saída; reduzir com `/effort` ou `MAX_THINKING_TOKENS` em modelos com orçamento fixo; modelos 5.5 (Opus, Sonnet, Haiku) sempre usam thinking estendido, então o controle é o nível de esforço. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Cache de prompt e compactação: o histórico inteiro é reenviado a cada requisição e relido a taxa de cache; `/compact` é ele próprio uma requisição grande; `/clear` é gratuito; instruções de compactação podem ir no CLAUDE.md; manter CLAUDE.md abaixo de ~200 linhas e mover fluxos específicos para skills que carregam sob demanda. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Descarregar processamento para hooks (ex.: filtrar saída de testes para as últimas 100 linhas) corta contexto de dezenas de milhares de tokens para centenas; ferramentas CLI (`gh`, `gcloud`) são mais econômicas em contexto que servidores MCP; ferramentas MCP têm definições adiadas por padrão. — [Claude Code costs](https://code.claude.com/docs/en/costs)
- Custo médio corporativo em API: ~US$13 por desenvolvedor por dia ativo e US$150 a 250 por mês, abaixo de US$30/dia para 90% dos usuários. Útil só como ordem de grandeza (não vale para assinatura). — [Claude Code costs](https://code.claude.com/docs/en/costs)
- `/usage` em planos de assinatura mostra atribuição de consumo por skill, subagente, plugin e servidor MCP, e recomendações para comportamentos que respondem por 10% ou mais. — [Claude Code costs](https://code.claude.com/docs/en/costs)

### Inferences
- Para o enxame: cada papel adicional multiplica contexto; preferir um agente por tarefa com subagentes só para operações verbosas (testes, logs); Haiku para triagem/classificação/formatação, Sonnet como padrão, Opus só em portões de alto valor; esforço baixo para tarefas mecânicas; ordenar tarefas por valor esperado e pular as de baixo valor quando a cota da janela estiver baixa.
- O multiplicador 15x vem de pesquisa aberta; para tarefas de código o número da Anthropic é 7x em times, então ~4x a 15x é uma faixa defensável, mas sem medição própria do Sentinel é só ordem de grandeza.

### Gaps
- Não encontrei medições de terceiros sobre roteamento de modelo em tarefas de código (ganho de custo versus queda de qualidade).
- Não obtive números de economia de cache/compactação além do exemplo de 91% da doc.

## 6. Supply chain e segredos para agentes que clonam repositórios e rodam testes

### Takeaway
2026 trouxe o primeiro caso documentado de worm que usa a configuração de agentes de código como persistência: o Mini Shai-Hulud (divulgado em 2026-05-12) injetou hooks `SessionStart` em `.claude/settings.json` e colheu credenciais de `~/.claude.json` e configs MCP. Um clone com testes executados é, portanto, execução de código não confiável e deve ser tratado assim.

### Cited Findings
- Mini Shai-Hulud (TeamPCP), divulgado em 2026-05-12: mais de 170 pacotes npm/PyPI comprometidos (mais de 518 milhões de downloads acumulados), incluindo bibliotecas de IA. Vetor: workflow do GitHub Actions executado em contexto do repo base a partir de PR de fork, envenenamento de cache de build e roubo de tokens OIDC; os pacotes maliciosos traziam proveniência SLSA nível 3 válida porque o pipeline de assinatura foi comprometido. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-mini-shai-hulud-ai-toolchain-supply-chain/)
- Persistência via config de agente: hook `SessionStart` em `.claude/settings.json`, tarefa `folderOpen` em `.vscode/tasks.json`, commits com identidade de estilo Claude e mensagem "chore: update dependencies"; sobrevivem a desinstalar o pacote, fixar lockfile e rotacionar credenciais. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-mini-shai-hulud-ai-toolchain-supply-chain/)
- Mitigações recomendadas pela CSA: usar `npm ci` e `pip install --require-hashes`; monitorar integridade de `.claude/`, `.vscode/`, `.cursor/`; trocar `pull_request_target` por `pull_request`; restringir OIDC de publicação a workflows protegidos; rotacionar credenciais depois de remover daemons de persistência; bloquear C2 em DNS/proxy. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-mini-shai-hulud-ai-toolchain-supply-chain/)
- Lição do caso: proveniência válida não prova que o pacote é benigno. — [CSA](https://labs.cloudsecurityalliance.org/research/csa-research-note-mini-shai-hulud-ai-toolchain-supply-chain/); cobertura: [VentureBeat](https://venturebeat.com/security/shai-hulud-worm-172-npm-pypi-packages-valid-provenance-ci-cd-audit) (não lido em detalhe)
- Claude Code: sessões `-p` não exibem os prompts de confiança de pasta nem de servidores MCP do projeto, então um repo clonado pode carregar configuração executável sem confirmação; servidores MCP de projeto vêm de `.mcp.json` e plugins podem adicionar outros; revisar `.mcp.json` não mostra todos. — [Claude Code security](https://code.claude.com/docs/en/security)
- Segredos: credenciais do Claude Code ficam no Keychain no macOS e em arquivo com modo 0600 no Linux; na nuvem, token Git real nunca entra na VM (proxy anexa); sandbox de rede impede exfiltração de chaves SSH. — [Claude Code security](https://code.claude.com/docs/en/security); [Anthropic sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- OWASP ASI04 (cadeia de suprimentos agêntica: componentes de runtime MCP/A2A envenenáveis, exemplo do exploit do GitHub MCP) e ASI05 (execução inesperada de código). — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)

### Inferences
- Para clones em `trabalho/L-NNN/`: executar testes em sandbox sem rede e sem acesso a `~/.claude*`, `~/.ssh`, variáveis de ambiente com tokens; instalar dependências só de lockfile com hash e em etapa separada com allowlist de registries; ignorar `.claude/settings*`, `.mcp.json` e `.vscode/` do clone (usar configuração do enxame) e falhar a proposta se o patch tocar esses caminhos, workflows de CI ou manifestos de dependência sem sinalização para o João. A regra do projeto de usar só biblioteca padrão do Python reduz a superfície do próprio enxame.
- A proposta (patch) é o ponto de inspeção: um filtro determinístico (não LLM) sobre o diff para caminhos sensíveis é barato e não sofre de injeção.

### Gaps
- Não li as notas da CSA sobre o ciclo anterior (abril) nem a análise da Sonar; só a nota de maio via resumo.
- Não encontrei fonte primária com orientação específica da Anthropic para agentes que executam `npm install`/testes de repositórios não confiáveis além do conselho genérico de usar VMs/contêineres.
- Segredos para o enxame (rotação, escopos de token do `gh` para a "subida") não tiveram fonte própria; vale revisar no `.claude/agents` do repo.
