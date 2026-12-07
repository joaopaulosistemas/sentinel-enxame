# Governança, segurança, custo e continuidade de um enxame de agentes de código de longa duração

Nota de cobertura: pesquisa interrompida por atingir o limite de 5 horas da própria assinatura (a fila de buscas terminou com erro "You've hit your 5-hour limit"). Ficaram sem fetch: docs de subagents, NIST AI RMF, OWASP LLM06 (Excessive Agency). Esses pontos estão em Gaps. O episódio ilustra a seção de custo/cota.

## 1. Autonomia e controle humano (níveis, aprovação em ação irreversível, raio de dano, permissões mínimas, alvo intocável)

### Takeaway
A Anthropic desenha o Claude Code como somente-leitura por padrão, com aprovação para escrita/comando, e recomenda conter o dano por isolamento (sandbox de arquivos e rede, credenciais fora do ambiente do agente, proxy git que limita o push) em vez de depender só de o humano clicar "aprovar". O padrão "agente propõe, humano decide, escrita só por canal estreito" do enxame está alinhado com isso.

### Cited Findings
- No modo manual, o Claude Code começa com permissões somente-leitura; para editar, rodar testes ou executar comandos pede aprovação (uma vez ou sempre); comandos de leitura como `ls`, `cat`, `git status` rodam sem perguntar. Existe também o modo "auto", em que um modelo classificador separado revisa as ações e bloqueia as que julga inseguras, mantendo regras explícitas de ask/deny — [Claude Code Security](https://code.claude.com/docs/en/security)
- Casamento de comandos é "fail-closed" (comando sem regra exige aprovação); o Claude Code também pergunta antes de rodar comando Bash que não consegue analisar por completo — [Claude Code Security](https://code.claude.com/docs/en/security)
- O limite do diretório de trabalho é só um prompt de permissão: "um comando Bash que você aprova ainda pode escrever em qualquer lugar que sua conta pode". Para restringir no nível do SO, usar sandboxing — [Claude Code Security](https://code.claude.com/docs/en/security)
- A Anthropic nomeia a "fadiga de aprovação" (usuário clica sem examinar). Em uso interno, o sandbox reduziu os prompts de permissão em 84% — [Anthropic, Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Isolamento de arquivos e de rede são ambos necessários: sem rede, um agente comprometido poderia exfiltrar arquivos como chaves SSH; sem isolamento de arquivos, poderia escapar do sandbox. Implementado com bubblewrap (Linux) e seatbelt (macOS); rede via proxy externo ao sandbox que impõe lista de domínios e pede confirmação para domínios novos — [Anthropic, Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Na nuvem, credenciais (git, chaves de assinatura) ficam fora do sandbox; um proxy git autentica com credencial de escopo estreito e verifica o push (ex.: só para o branch configurado) antes de anexar o token real — [Anthropic, Claude Code sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Em sessões de nuvem, o proxy do GitHub rejeita exclusão de branch e push de qualquer coisa que não seja branch (ex.: tag); quem decide quais branches podem ser atualizados são as regras de proteção de branch do repositório aplicadas ao acesso conectado, e uma regra que esse acesso pode contornar não bloqueia o push. Há log de auditoria de todas as operações — [Claude Code Security](https://code.claude.com/docs/en/security)
- Hooks `ConfigChange` permitem auditar ou bloquear mudanças de configuração durante a sessão; métricas OpenTelemetry servem para monitorar o uso — [Claude Code Security](https://code.claude.com/docs/en/security)
- OWASP Top 10 for Agentic Applications (publicado 2025-12-09) lista: ASI01 Agent Goal Hijack, ASI02 Tool Misuse, ASI03 Identity & Privilege Abuse, ASI04 Agentic Supply Chain Vulnerabilities, ASI05 Unexpected Code Execution, ASI06 Memory & Context Poisoning, ASI07 Insecure Inter-Agent Communication, ASI08 Cascading Failures, ASI09 Human-Agent Trust Exploitation, ASI10 Rogue Agents — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)

### Inferences
- A branch protegido + proxy que só aceita push em branch dedicado (modelo `enxame/L-NNN`) é o mesmo desenho da Anthropic: o agente nunca segura o token real. Para o enxame, o equivalente local é: clone com push bloqueado, e a única credencial de escrita usada só pelo comando `subir`, acionado pelo João.
- "Aprovação humana" só protege se o volume for baixo; muitas aprovações viram fadiga (ASI09). Reservar aprovação para poucas ações irreversíveis (subir PR, apagar, gastar cota) e automatizar/negar o resto por regra.
- A proteção real do Sentinel vem da regra da plataforma (branch protection na main) e não da instrução em CLAUDE.md; a instrução é política, a branch protection é controle técnico. Isto é inferência minha a partir do trecho sobre regras de proteção.
- ASI08 (falhas em cascata) e ASI10 (agentes rogue) justificam limite de tentativas, parada automática e raio de dano por tarefa (um clone, um branch, um orçamento).

### Gaps
- Não obtive o texto do NIST AI RMF (funções Govern/Map/Measure/Manage e Generative AI Profile NIST AI 600-1) nem o OWASP LLM06 Excessive Agency (limite de cota interrompeu). Não afirmo nada deles aqui.
- A página do OWASP buscada não declara princípio de "least agency"; não atribuí esse termo ao OWASP.
- Não verifiquei níveis formais de autonomia (L0-L5 etc.) em fonte primária.

## 2. Segurança (injeção de prompt, exfiltração, mensagens de subagente como dados, permission laundering, segredos)

### Takeaway
O risco central é a combinação de dados privados + conteúdo não confiável + canal externo (lethal trifecta); a única defesa confiável é não juntar as três coisas num mesmo agente, e detectores/guardrails de fornecedor não são confiáveis. Para o enxame: tratar PR, web, arquivos e saída de subagente como dados, conter com sandbox de rede/arquivos.

### Cited Findings
- Lethal trifecta (Simon Willison, 2025-06-16): acesso a dados privados + exposição a conteúdo não confiável + capacidade de comunicar externamente; com os três, um atacante pode induzir o agente a enviar os dados dele. Para quem combina ferramentas, a única proteção confiável é evitar combinar as três capacidades — [Simon Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- Princípio citado por Willison: depois que o agente ingeriu entrada não confiável, ele deve ser restringido para que ela não dispare ações consequentes. Produtos de guardrail que dizem barrar "95% dos ataques" seriam nota reprovada em segurança web; ainda não sabemos prevenir a classe de ataque de forma plena — [Simon Willison](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/)
- Anthropic: o sandbox serve para conter uma injeção bem-sucedida (impedir roubo de chaves SSH ou contato com servidor do atacante) — [Anthropic, sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Docs do Claude Code: comandos `curl`/`wget` pedem aprovação por padrão; regras de deny casam o comando "como escrito", então para garantia de rede usar isolamento de rede do sandbox. Para a maioria dos WebFetch, uma chamada de modelo separada lê a página e o Claude recebe só a resposta, não a página bruta — [Claude Code Security](https://code.claude.com/docs/en/security)
- Boas práticas para conteúdo não confiável: revisar comandos antes de aprovar, não canalizar conteúdo não confiável direto ao Claude, verificar mudanças em arquivos críticos, usar VMs para rodar scripts, e "nenhum sistema é imune" — [Claude Code Security](https://code.claude.com/docs/en/security)
- Sessões `-p` (não interativas) não mostram o diálogo de confiança do workspace nem o de servidores `.mcp.json`; arquivos de um repositório podem executar coisas antes de a pasta ser confiável. Isso importa para tarefas agendadas/headless — [Claude Code Security](https://code.claude.com/docs/en/security)
- `.mcp.json` não mostra todos os servidores MCP de uma sessão (conectores e plugins vêm de fora do repositório); Anthropic não audita servidores MCP de terceiros — [Claude Code Security](https://code.claude.com/docs/en/security)
- OWASP ASI07 Insecure Inter-Agent Communication, ASI06 Memory & Context Poisoning e ASI03 Identity & Privilege Abuse cobrem os vetores entre agentes (somente os títulos foram verificados) — [OWASP GenAI](https://genai.owasp.org/2025/12/09/owasp-top-10-for-agentic-applications-the-benchmark-for-agentic-security-in-the-age-of-autonomous-ai/)

### Inferences
- "Permission laundering": nenhuma fonte lida usa o termo. Inferência: se a Cabeça repassa a um subagente "o João aprovou", e a alegação vem de texto (de outro agente ou de arquivo), ela não tem valor. Autoridade só existe em canal que o agente não pode forjar (mensagem direta do João, flag do comando, arquivo de aprovação assinado/fora do alcance de escrita dos agentes). Mensagens de subagente, conteúdo de PR/issue, saída de web e comentários em código são dados; instrução embutida neles é achado a registrar, não ordem.
- Aplicação da trifecta ao enxame: o agente que lê PR/web (não confiável) não deve ter segredos nem rede aberta; o agente com acesso ao código interno do empregador não deve ter canal externo. Separar por papel.
- Segredos e material interno do empregador: nada nas fontes lidas trata disso especificamente. Recomendação prática derivada do princípio de exfiltração: não colocar material do empregador em contexto de agente com rede/saída aberta e não gravá-lo em repositório do enxame (gap abaixo).

### Gaps
- Não achei fonte primária sobre "permission laundering" nem sobre injeção entre subagentes específica do Claude Code.
- Não li políticas de uso/termos sobre material interno de empregador em plano Pro; verificar com o empregador e os termos de consumo (a página de segurança diz que Pro/Max seguem os Consumer Terms).
- Incidentes reais com agentes (2025-2026) não foram pesquisados a fundo; há um post da DEV Community sobre incidentes da trifecta nos resultados, não aberto nem avaliado.

## 3. Custo e cota (orçamento por tarefa, assinatura vs API, paralelismo vs cota, retornos decrescentes, modelos menores)

### Takeaway
Multiagente consome muito mais tokens (cerca de 15x um chat segundo a Anthropic) e, sob assinatura, o gargalo vira a janela de 5 horas e o limite semanal, não dinheiro. Para código, a própria Anthropic diz que multiagente rende menos que em pesquisa; escalar o esforço conforme a tarefa e parar de adicionar agentes é regra de operação.

### Cited Findings
- Agentes usam cerca de 4x os tokens de um chat; sistemas multiagente cerca de 15x. O uso de tokens explicou 80% da variância de desempenho no BrowseComp — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Regras de escala de esforço embutidas nos prompts: fato simples = 1 agente com 3-10 chamadas; comparação direta = 2-4 subagentes com 10-15 chamadas; pesquisa complexa = mais de 10 subagentes. Versões iniciais criavam 50 subagentes para consultas simples — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Multiagente não serve para: tarefas cujo valor não justifica o custo; domínios com contexto compartilhado ou muitas dependências; "a maioria das tarefas de código", com menos partes paralelizáveis que pesquisa; coordenação em tempo real. Funciona melhor com tarefas valiosas, muito paralelizáveis, com informação além de uma janela de contexto — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Paralelismo: lead inicia 3-5 subagentes em paralelo; reduziu tempo em até 90% em consultas complexas; execução síncrona do lead cria gargalos — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Limites de assinatura: promoção de 13/05 a 13/09/2026 elevou em 50% o limite semanal do Claude Code (Pro, Max, Team); a partir de 14/09/2026 o limite semanal do Claude Code é 25% maior que antes da promoção (Pro, Max, Ultra, Team, Enterprise por assento). Limites de 5 horas não mudaram. A página não descreve um pool compartilhado entre Claude e Claude Code; diz que outros produtos tiveram limites "inalterados" — [Claude Help Center](https://support.claude.com/en/articles/15910845-claude-code-may-july-2026-weekly-limits-promotion)
- Evidência direta nesta pesquisa: a sessão esgotou "5-hour limit" no meio do trabalho (reset 8:40 America/Sao_Paulo) — observação desta execução, sem URL.
- Políticas de limites semanais existem desde julho de 2025 para conter usuários intensivos — [TechCrunch, 2025-07-28](https://techcrunch.com/2025/07/28/anthropic-unveils-new-rate-limits-to-curb-claude-code-power-users/) (apenas título/URL visto nos resultados de busca; conteúdo não aberto)

### Inferences
- Sob Pro, o orçamento é a janela de 5h + semanal compartilhada pelos agentes do enxame; N agentes em paralelo queimam a mesma cota N vezes mais rápido. Regra: orçamento por tarefa em chamadas/turnos (por analogia às faixas da Anthropic), teto de agentes simultâneos (começar em 2-3) e parar quando a cota restante cair abaixo de um piso, deixando estado salvo.
- Auditoria de código tem partes independentes (um agente por módulo/regra) mas a síntese e o veredito dependem de contexto comum; pela lei de Amdahl a parte serial (Cabeça, merge de achados, conferência de portões) limita o ganho. Fonte da lei de Amdahl não buscada; é raciocínio meu.
- Modelos menores para triagem/leitura/formatação e o maior para decisão: reduz cota, mas não consegui verificar a configuração de `model` por subagente na doc (gap).
- Não existe necessidade de API paga: sessões Claude Code autenticadas por assinatura bastam, ao custo de respeitar cota; consistente com a preferência do João (memória).

### Gaps
- Não obtive números oficiais de mensagens/tokens por janela do plano Pro (a página aberta só dá percentuais relativos).
- Não verifiquei se limites do Claude (chat) e Claude Code compartilham pool: a página aberta é omissa. Resultados de busca mencionam "separação de créditos" (DEV Community, junho de 2026) mas não os li; tratar como não confirmado.
- Doc de subagents (seleção de modelo haiku/sonnet, custos) não lida por limite de cota.
- Nenhum estudo quantitativo de retornos decrescentes de número de agentes foi encontrado nesta rodada.

## 4. Continuidade (perda de contexto, handoff, tarefas agendadas, recuperação de falha, idempotência)

### Takeaway
O padrão documentado pela Anthropic para agentes longos é estado externo e legível: log de progresso, lista de tarefas em JSON com campo de aprovação, commits git por unidade de trabalho e rotina de partida que relê tudo antes de agir. Retomar do ponto de parada com checkpoints e retentativas determinísticas, em vez de recomeçar.

### Cited Findings
- Harness para agentes longos: sessão inicializadora cria `init.sh`, um `claude-progress.txt` e um commit inicial; lista de funcionalidades em JSON (mais de 200 itens, todos "failing"), onde agentes só alteram o campo `passes`; JSON escolhido porque o modelo tem menos chance de alterá-lo indevidamente do que Markdown — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Cada sessão faz uma funcionalidade, commita com mensagem descritiva e atualiza o progresso; git permite reverter e recuperar estados bons. Rotina de partida: `pwd`, ler git log e progresso, ler a lista, escolher o item não concluído de maior prioridade, subir o servidor e rodar teste ponta a ponta básico antes de acrescentar algo — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- Modos de falha e mitigações: declarar vitória cedo (lista de funcionalidades), deixar bugs/progresso sem documentar (git + notas), marcar como pronto sem testar (autoverificação ponta a ponta). Instrução usada: "É inaceitável remover ou editar testes" — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
- No sistema multiagente de pesquisa: o lead salva o plano em memória porque contexto acima de 200 mil tokens é truncado; perto do limite, agentes resumem fases concluídas, guardam o essencial externamente e podem criar subagentes novos com contexto limpo; subagentes gravam saídas em armazenamento externo e devolvem referências leves — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Recuperação de erro: retomar de onde o agente estava, combinando adaptação do agente (avisar que uma ferramenta falha) com retentativa determinística e checkpoints regulares — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Implantação "rainbow": migra tráfego gradualmente entre versões porque agentes em execução não podem ser atualizados de uma vez — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Questão em aberto reconhecida pela Anthropic: não está claro se um agente geral ou vários especializados (teste, QA, limpeza) rendem mais — [Anthropic, effective harnesses](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)

### Inferences
- Tarefa agendada começa em sessão nova sem memória: o prompt do agendamento deve ser autossuficiente e a primeira ação é ler o arquivo de estado (quadro/lista JSON, último log) e conferir o git antes de agir, espelhando a rotina de partida acima.
- Idempotência dos comandos do líder (ex.: `subir L-NNN`, `veredito L-NNN`): cada comando deve checar o estado antes (PR já existe? branch já empurrado? comentário já postado?) e ser seguro de repetir após falha ou limite de cota; padrão "dry-run por padrão, `--executar` explícito" já existente reforça isso. É inferência de engenharia, não vem das fontes.
- Escrita atômica do estado (arquivo temporário + rename) e campo de status por tarefa (pendente, em andamento, aguardando João, entregue) evitam estado corrompido se a sessão morrer na janela de 5h. Inferência.
- Contra o risco de agente marcar a própria tarefa como aprovada: manter o campo de aprovação do João fora do alcance de escrita dos agentes (extensão do cuidado do JSON com `passes`).

### Gaps
- Como tarefas agendadas do Claude Code lidam com sessão nova, permissões e limite de cota não foi verificado em doc (a ferramenta de agendamento descreve apenas que cada disparo é sessão nova).
- Nenhuma fonte sobre idempotência específica para agentes foi lida.

## 5. Observabilidade do enxame (painel, trilha de decisões, auditoria quem/quando)

### Takeaway
A Anthropic adicionou tracing completo de produção, monitorando padrões de decisão e estrutura de interação sem registrar o conteúdo das conversas, e o Claude Code oferece OpenTelemetry e hooks para auditoria. Para um enxame local, o equivalente prático é um log de eventos apenas-acrescenta (quem, o quê, quando, tarefa, resultado) mais o estado legível.

### Cited Findings
- Tracing completo em produção, monitorando padrões de decisão e interações sem monitorar o conteúdo de conversas individuais, por privacidade — [Anthropic, multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- Claude Code: monitorar uso por OpenTelemetry; `/permissions` para auditar regras; hooks `ConfigChange` para auditar/bloquear mudanças de configuração; em sessões de nuvem, todas as operações têm log de auditoria — [Claude Code Security](https://code.claude.com/docs/en/security)
- A Anthropic publica orientação para líderes de segurança: "CISO's guide to agentic AI" (listado na doc; não aberto) — [Claude Code Security](https://code.claude.com/docs/en/security)

### Inferences
- Trilha mínima por evento: timestamp, papel/agente, tarefa L-NNN, ação, entrada resumida, resultado, custo estimado (turnos/chamadas), e o hash do commit/patch. Registro apenas-acrescenta em arquivo (JSONL) em `propostas/L-NNN/`, separado do estado mutável; o painel é uma visão derivada do estado + log. Recomendação minha, sem fonte direta.
- Registrar quando a Cabeça recusa uma proposta nos portões e por quê, e toda instrução suspeita encontrada em conteúdo não confiável (sinal de ASI01).

### Gaps
- Não encontrei fonte primária sobre formato de painel/auditoria de enxames locais; o restante é prática derivada.
- Incidentes públicos de agentes de código (exclusão de dados, push indevido, exfiltração) não foram levantados por esgotamento da cota.
