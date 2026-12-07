# Tarefas: Enxame de evolução do Sentinel

**Testes**: obrigatórios (constituição, princípio II); em cada história vêm junto com a implementação.
**Formato**: `- [x] [ID] [História] Descrição`.

## Fase 1: Quadro e ondas (US1, US2, US6)

- [x] T001 [US1] Testes de quadro: lacuna com área inexistente recusada, transição inválida recusada, histórico registrado (`tests/test_quadro.py`)
- [x] T002 [US1] `enxame/quadro.py`: `Quadro`, `Lacuna`, `Onda`, transições, carregar/salvar
- [x] T003 [US2] Testes e implementação de `planejar`: uma por área livre, por prioridade, limite de vagas, branch sugerida
- [x] T004 [US6] Onda atual, abrir, pronta para fechar

## Fase 2: Reivindicação ligada ao quadro (US3)

- [x] T005 [US3] `lacuna_id` e `renovada_em` na reivindicação; prazo conta da renovação
- [x] T006 [US3] CLI `reivindicar` move a lacuna para `em-andamento`; `renovar`; `recolher` devolve lacunas ao backlog

## Fase 3: GitHub e Verificador (US4)

- [x] T007 [US4] `enxame/gh.py` com executor injetável: checks, arquivos, PRs da onda, artefato de métricas, comentar, merge, criar branch, abrir PR, estado do PR
- [x] T008 [US4] `enxame/verificador.py`: CI pendente, métricas antes/depois, métrica ausente
- [x] T009 [US4] Portão `metrica-ausente` em `portoes.py`

## Fase 4: Fila persistente (US5)

- [x] T010 [US5] `fila.py`: carregar/salvar, item com lacuna e commit

## Fase 5: Rodada, estado, escritório e LOG (US7, US8, US9)

- [x] T011 [US9] `enxame/log.py`
- [x] T012 [US8] `estado.py`: montar a partir do quadro e da fila (um agente por área)
- [x] T013 [US8] `escritorio.py` + `escritorio/modelo.html` (pixel art, estado embutido e escapado)
- [x] T014 [US7] `enxame/rodada.py`: recolher, onda, descobrir PRs, fila, fechar onda, planejar, gravar; seco por padrão
- [x] T015 [US7] CLI: `quadro` (adicionar, mover, listar), `planejar`, `onda` (status, abrir; o fechamento é da rodada), `verificar`, `rodada`, `escritorio`, `renovar`

## Fase 6: Fechamento

- [x] T016 Atualizar agentes (`.claude/agents/`) e README para os comandos novos
- [x] T017 Conferência cruzada spec × plano × tarefas × código (equivalente ao `/speckit-analyze`)
- [x] T018 CI verde no GitHub (commit 395c4ff)
- [x] T019 (João) D1: ~~artefato `metricas-enxame` para branches `enxame/`~~ deixou de valer: o enxame não cria branch no Sentinel; as métricas vêm da cópia local
- [ ] T020 (João) D2: reliberar a spec 003 do Sentinel
- [ ] T021 (João) D3: trocar o agendamento do `sentinel-ciclo` pela rodada da Cabeça

## 2026-12-04: modo proposta (pedido do João: "o Sentinel é intocável")

- [x] T030 `gh.py` só de leitura: `somente_leitura` recusa método diferente de GET e campos de corpo; métodos de escrita removidos
- [x] T031 `copia.py`: clone raso em `trabalho/L-NNN/` com push bloqueado (URL inválida + hook `pre-push`); patch contra a base
- [x] T032 `proposta.py`: `propor` roda os testes na cópia e grava `propostas/L-NNN/` (patch, proposta.json); `parecer.md` pela Cabeça
- [x] T033 Portões sobre a proposta (`testes-falharam`, `proposta-vazia`); métrica sem número vira pendência para o João
- [x] T034 Quadro: `revisao` → `aguardando-aprovacao`; onda só no quadro; `aprovar`/`rejeitar` do João; fila de merge e verificador de PR removidos
- [x] T035 Escritório: painel "Esperando você" no lugar da fila de merge
- [x] T036 Stage: `stage.py` monta a pilha do CEO (`stage/PILHA.md` e `stage` no estado), com conflitos entre propostas
- [x] T037 Proposta no stage libera a área e a reivindicação; a onda fecha com lacunas no stage; devolvida de onda fechada volta a ser avaliada
- [x] T038 Escritório: sala do CEO com a pilha na mesa e o painel "Mesa do CEO · stage"
- [x] T039 Vagas por área: `trabalhadores_por_area` (2) e `trabalhadores_ativos` (6); vaga `trabalhador-<área>-<n>`; escritório com uma coluna por área e uma fileira por vaga
- [x] T040 Trava (`flock` em `estado/.trava`) nos comandos que regravam o estado, para trabalhadores em paralelo
- [x] T041 Duas áreas novas: `backend-qualidade` (eixos 4 e 9) e `integracao-operacao` (eixos 3, 5 e 8), conferidas contra o Sentinel sem arquivo com dois donos
- [x] T042 Stage sinaliza ao CEO mudanças em CI, autenticação e migração de banco (`sinalizar_no_stage`)
- [x] T043 A rodada solta reivindicações de lacunas que já estão no stage ou feitas, inclusive as antigas
- [x] T044 Lacunas L-008 a L-011 para os eixos 4, 5, 8 e 9
- [x] T045 Dependência entre lacunas (`depende_de`, `quadro adicionar --depende-de`): quem depende de proposta ainda no stage não é planejada
- [x] T046 Trabalhador amplia a própria reivindicação (mesmo id e lacuna) em andamento; testes da API passam a ter o dono das pastas de produção
