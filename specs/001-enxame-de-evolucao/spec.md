# Especificação: Enxame de evolução do Sentinel

**Branch da funcionalidade**: `001-enxame-de-evolucao`
**Criada em**: 2026-12-04
**Status**: Implementada no código em 2026-12-04 (ver `tasks.md`). Depende de D1 e D2 para rodar contra o Sentinel de verdade.
**Origem**: pedido do João: um enxame de agentes que cria várias estratégias em paralelo para evoluir o Sentinel, sem choque entre elas, com uma agente Cabeça que evita conflito de merge, código duplicado e problemas graves, diminuindo a janela de evolução. Tudo fora do repositório do Sentinel.

> **Atualização 2026-12-04 (modo proposta).** O João decidiu que o Sentinel é intocável. Merge, fila de merge, branch de onda e PR no Sentinel deixaram de existir: o enxame trabalha numa cópia local e entrega propostas num stage que o João aprova. As histórias 4, 5 e 6 e as respostas sobre merge abaixo ficam como histórico; os requisitos valem como estão em FR e SC.

## Linha de base: o que já existe (commit `bef8d71`)

- Mapa de áreas conferido contra o Sentinel, arquivos quentes e caminho proibido (`audit-rules/calibracao/`).
- Reivindicações com veto de área errada, arquivo quente, caminho proibido, sobreposição e regra duplicada.
- Extração das assinaturas de regra do Sentinel (`extrair-regras`) e conferência do mapa (`conferir-areas`).
- Portões de merge e fila em série em memória.
- Agentes Cabeça, trabalhador e verificador em `.claude/agents/`.

## Clarifications

### Session 2026-12-04

- Q: Quantos trabalhadores? → A: Começa com 2 (`trabalhadores_ativos`), áreas Regras e precisão e Profundidade; o terceiro entra depois de duas ondas com conflito abaixo de 10%.
- Q: Onde roda a Cabeça? → A: Tarefa agendada do plano Pro do João, a cada 4h, substituindo o agendamento do `sentinel-ciclo` (D3). Sem API paga.
- Q: Quantos merges por rodada? → A: Um. Depois de um merge os outros PRs precisam de rebase e CI nova.
- Q: Quem faz o merge da onda na `main`? → A: A Cabeça, com CI verde, como o João já autorizou para o ciclo.
- Q: Onde fica o escritório? → A: Página estática gerada a cada rodada com o estado embutido (`escritorio/index.html`), abre em qualquer navegador sem servidor.

## Cenários de usuário e testes *(obrigatório)*

### História 1 — Quadro de lacunas com ondas (P1)

O João e a Cabeça mantêm um quadro kanban: cada lacuna tem área, eixo do placar, prioridade e status; cada onda funciona como uma sprint.

**Teste independente**: adicionar lacunas, movê-las e listar por status.

1. **Dado** uma lacuna nova com área inexistente, **quando** é adicionada, **então** é recusada.
2. **Dado** uma lacuna em `backlog`, **quando** é movida para `feito` sem passar por `em-andamento`, **então** a mudança é recusada (transições válidas apenas).
3. **Dado** qualquer mudança de status, **então** o histórico da lacuna registra de, para, quando e motivo.

### História 2 — Planejar a onda sem choque (P1)

A cada rodada a Cabeça escolhe, para cada área livre, a lacuna de maior prioridade do backlog, até o limite de trabalhadores.

1. **Dado** 2 vagas e lacunas em 3 áreas, **quando** a Cabeça planeja, **então** escolhe no máximo 2, uma por área, por prioridade.
2. **Dado** uma área com lacuna em andamento, **então** ela não recebe outra.
3. **Dado** o planejamento, **então** cada lacuna escolhida sai com a branch sugerida `enxame/<area>/<id>` e a base `evolucao/onda-N`.

### História 3 — Reivindicação ligada ao quadro (P1)

Quando a reivindicação de uma lacuna é liberada, a lacuna passa a `em-andamento` com o agente. Reivindicação vencida devolve a lacuna ao backlog. O trabalhador pode renovar a reivindicação para dar sinal de vida.

### História 4 — Verificador às cegas monta o resultado do PR (P1) · *substituída pelo modo proposta*

O Verificador lê no GitHub só o status da CI, a lista de arquivos e o artefato de métricas (`contracts/metricas-enxame.md`) do PR e da branch da onda, e monta o `pr.json`.

1. **Dado** CI ainda rodando, **então** o resultado é "pendente" e a fila espera.
2. **Dado** uma métrica ausente no artefato, **então** o portão correspondente veta (portão sem número é veto).

### História 5 — Fila de merge persistente (P1) · *substituída pelo modo proposta*

A fila sobrevive entre rodadas. A Cabeça decide só sobre a cabeça da fila: merge, devolver com os vetos como comentário no PR, ou esperar. Um merge por rodada. PR devolvido só volta à fila quando o commit mudar.

### História 6 — Ondas (P2)

A Cabeça abre a onda criando `evolucao/onda-N` a partir da `main`. Quando todas as lacunas da onda estão `feito`, abre o PR da onda para a `main` e, com CI verde, faz o merge e fecha a onda.

### História 7 — Rodada da Cabeça num comando (P1)

`python -m enxame rodada` faz, em ordem: recolher reivindicações vencidas, garantir onda aberta, descobrir PRs novos, processar a fila, fechar onda se pronta, planejar, gravar estado, escritório e LOG. Sem `--executar`, só mostra o que faria. A saída diz quais lacunas a Cabeça deve despachar para trabalhadores.

### História 8 — Escritório ao vivo (P2)

A cada rodada é gerado `escritorio/index.html`, em pixel art, com o estado embutido: cada área é uma mesa com seu agente e status, a fila e as métricas da onda ficam no painel da Cabeça, e o mural mostra os últimos eventos.

### História 9 — LOG da coordenação (P3)

Toda decisão da Cabeça (merge, veto, devolução, recolhimento, abertura e fechamento de onda) vira uma linha em `estado/LOG.md`.

## Requisitos funcionais

- **FR-001** Quadro em `estado/quadro.json` com lacunas e ondas; transições: `backlog→planejada→em-andamento→aguardando-aprovacao→feito` (o João aprova), `em-andamento|aguardando-aprovacao→devolvida` (portão ou rejeição do João), `planejada|em-andamento|devolvida→backlog` (recolhimento).
- **FR-002** Planejamento por vaga livre e prioridade, limitado por `trabalhadores_ativos` e por `trabalhadores_por_area`; cada pasta do Sentinel tem no máximo um dono (5 áreas em `config/areas.json`).
- **FR-003** Reivindicação com `lacuna_id` opcional; liberar move a lacuna; `renovar` atualiza o sinal de vida; `recolher` devolve lacunas.
- **FR-004** O Sentinel é intocável: acesso ao GitHub só de leitura (`gh` com GET); o trabalho acontece numa cópia em `trabalho/L-NNN/` com push bloqueado.
- **FR-005** `propor` roda os testes na cópia e grava `propostas/L-NNN/` (patch, números); os portões leem só os números; métrica ausente vira pendência mostrada ao João, não veto.
- **FR-006** Stage: as propostas que passam nos portões formam a pilha do CEO (`stage/PILHA.md`), com conflitos entre propostas e avisos de CI, autenticação e migração de banco; proposta no stage solta área, vaga e reivindicação.
- **FR-007** A onda existe só no quadro e fecha quando todas as lacunas dela estão no stage ou feitas; aplicar uma proposta aprovada no Sentinel só a pedido do João.
- **FR-008** `rodada` orquestra tudo e devolve um relatório JSON com a lista `despachar`.
- **FR-009** `estado/estado.json` e `escritorio/index.html` gerados a cada rodada executada (`--executar`); o HTML escapa o estado embutido.
- **FR-010** LOG em `estado/LOG.md`.

## Critérios de sucesso

- **SC-001** Nenhuma proposta no stage com arquivo de outra área, arquivo quente ou caminho proibido; nenhuma escrita no Sentinel.
- **SC-002** Nenhuma regra nova com a mesma assinatura de outra.
- **SC-003** Até 6 lacunas em paralelo (2 por área), contra uma do `sentinel-ciclo` no mesmo período.
- **SC-004** Todos os comportamentos acima cobertos por teste unitário rodando na CI deste repositório.

## Dependências fora deste repositório (decisões do João)

- **D1** A CI do Sentinel precisa rodar a calibração também para branches `enxame/` (hoje só `ciclo/`) e publicar o artefato `metricas-enxame` (contrato em `contracts/metricas-enxame.md`). Mexe em `.github/` do Sentinel.
- **D2** Spec 003 do Sentinel (Medição e prova) implementada, porque é ela que produz recall e falso positivo por execução.
- **D3** Trocar o agendamento do `sentinel-ciclo` pela rodada da Cabeça, para não disputarem cota e arquivos.
