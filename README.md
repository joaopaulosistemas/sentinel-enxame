# sentinel-enxame

Coordenação do enxame de agentes que evolui o [Sentinel](https://github.com/joaopaulosistemas/sentinel), **fora do repositório do Sentinel**. Aqui ficam os agentes, o mapa de áreas, as reivindicações, os portões, a fila de merge e o estado que alimenta o escritório. No Sentinel entram só os PRs de evolução.

## Como funciona

```
sentinel-enxame (este repo)             sentinel (alvo)
┌─────────────────────────┐             ┌──────────────────────────┐
│ Cabeça (agendamento 4h) │── dispara ─▶│ worktree por trabalhador │
│  reivindicações/portões │             │ branch enxame/<área>/... │
│  fila de merge em série │◀── CI ──────│ PR → evolucao/onda-N     │
│  estado.json → escritório│── merge ──▶│ onda-N → main (CI verde) │
└─────────────────────────┘             └──────────────────────────┘
```

1. A Cabeça roda a cada 4h no plano Pro do João, como tarefa agendada: `python -m enxame rodada --executar`.
2. As lacunas vivem no quadro (`estado/quadro.json`): backlog → planejada → em-andamento → revisão → feito (ou devolvida). Uma onda é um sprint com branch `evolucao/onda-N`.
3. Cada trabalhador reivindica a lacuna e os caminhos antes de codar (`python -m enxame reivindicar`). Choques de área, arquivos quentes, sobreposição e regra duplicada são vetados.
4. O trabalhador entrega um PR no Sentinel contra a onda. A CI do Sentinel mede e publica os números na anotação `metricas-enxame` do check (e no artefato de mesmo nome, como reserva).
5. A rodada lê só números (CI, arquivos, métricas), roda os portões e faz um merge por vez. Quando todas as lacunas da onda estão feitas, abre o PR da onda para `main`.
6. A rodada grava o estado, o LOG e `escritorio/index.html` (pixel art, abre direto no navegador). A Cabeça republica essa página no Claude a cada rodada, sempre no mesmo link privado do João.

Especificação completa: `specs/001-enxame-de-evolucao/` (Spec Kit) e a constituição em `.specify/memory/constitution.md`.

## Estrutura

| Caminho | O que é |
|---|---|
| `config/enxame.json` | Repositório alvo, nº de trabalhadores, prazo das reivindicações, limites dos portões |
| `config/areas.json` | Dono de cada pasta do Sentinel, arquivos quentes (só a Cabeça) e caminhos proibidos (conjunto de validação) |
| `config/regras_existentes.json` | Assinaturas (CWE + linguagem + ponto de risco) das regras do Sentinel, geradas pelo `extrair-regras` |
| `enxame/` | Núcleo em Python, só biblioteca padrão |
| `.claude/agents/` | Cabeça, trabalhador e verificador |
| `estado/` | Quadro, fila, reivindicações ativas, estado do escritório e LOG |
| `exemplos/` | Modelos de reivindicação e de resultado de PR |
| `escritorio/` | `modelo.html` (pixel art) e o `index.html` gerado a cada rodada |
| `specs/`, `.specify/` | Especificação, plano, modelo de dados, contrato de métricas e tarefas |

## Comandos

```bash
python -m enxame rodada                                       # ensaio seco da rodada da Cabeça
python -m enxame rodada --executar                            # escreve no GitHub e no estado
python -m enxame quadro adicionar --titulo "..." --area profundidade --prioridade 2
python -m enxame quadro listar --status backlog
python -m enxame quadro mover L-001 backlog --motivo "..."
python -m enxame onda status
python -m enxame planejar                                     # o que seria despachado agora
python -m enxame reivindicar exemplos/reivindicacao-ok.json   # 0 = liberada, 1 = vetada
python -m enxame renovar R-0001                               # sinal de vida do trabalhador
python -m enxame verificar 123 --sha <commit> --area profundidade --agente trabalhador-profundidade
python -m enxame escritorio                                   # regenera o index.html a partir do estado
python -m enxame liberar R-0001
python -m enxame recolher                                     # devolve reivindicações vencidas
python -m enxame portoes exemplos/pr-ok.json                  # 0 = pode entrar na fila
python -m enxame extrair-regras ../sentinel                   # regenera config/regras_existentes.json
python -m enxame conferir-areas ../sentinel                   # falha se um arquivo tiver dois donos ou uma área ficar vazia
python -m unittest discover -s tests -t .
```

Não precisa instalar nada: só Python 3.10 ou mais novo, que já vem no runner do GitHub.

## Antes da primeira onda

- `config/areas.json` foi conferido contra o Sentinel em 2026-12-04: 216 arquivos em Regras e precisão, 44 em Profundidade, 255 em Arquitetura e dashboard, nenhum com dois donos. Os demais ficam sem dono e só entram com pedido à Cabeça.
- Rodar `extrair-regras` de novo a cada onda, porque as regras do Sentinel mudam.
- Dar à Cabeça acesso de escrita aos dois repositórios.
- **D1 (no Sentinel), feito:** o job `metricas-enxame` da CI (Sentinel #404 e #405) roda em PR `enxame/*`, em PR contra `evolucao/*` e no push de `evolucao/**`. Ele publica os números do contrato `specs/001-enxame-de-evolucao/contracts/metricas-enxame.md`. Sem eles, todo PR é vetado por `metrica-ausente`, de propósito.
- **Só REST:** nas sessões do Claude, a API GraphQL do GitHub e o download de artefatos são bloqueados. Por isso `enxame/gh.py` usa só `gh api` e `gh run list` e lê as métricas da anotação do check.
