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

1. A Cabeça roda a cada 4h no plano Pro do João, como tarefa agendada.
2. Cada trabalhador reivindica caminhos antes de codar (`python -m enxame reivindicar`). Choques de área, arquivos quentes, sobreposição e regra duplicada são vetados.
3. O trabalhador entrega um PR no Sentinel. A CI do Sentinel mede.
4. O Verificador monta o `pr.json` só com números da CI; a Cabeça roda `python -m enxame portoes` e faz o merge em série.
5. A Cabeça grava `estado/estado.json`, que o escritório lê.

## Estrutura

| Caminho | O que é |
|---|---|
| `config/enxame.json` | Repositório alvo, nº de trabalhadores, prazo das reivindicações, limites dos portões |
| `config/areas.json` | Dono de cada pasta do Sentinel, arquivos quentes (só a Cabeça) e caminhos proibidos (conjunto de validação) |
| `config/regras_existentes.json` | Assinaturas (CWE + linguagem + ponto de risco) das regras do Sentinel, geradas pelo `extrair-regras` |
| `enxame/` | Núcleo em Python, só biblioteca padrão |
| `.claude/agents/` | Cabeça, trabalhador e verificador |
| `estado/` | Reivindicações ativas, estado do escritório e LOG |
| `exemplos/` | Modelos de reivindicação e de resultado de PR |
| `escritorio/` | Lugar do escritório em pixel art quando ele ler o `estado.json` |

## Comandos

```bash
python -m enxame reivindicar exemplos/reivindicacao-ok.json   # 0 = liberada, 1 = vetada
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
