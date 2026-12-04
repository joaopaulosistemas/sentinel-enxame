# Plano: Enxame de evolução do Sentinel

## Contexto técnico

- Python 3.10+, só biblioteca padrão; testes com `unittest`.
- GitHub pela CLI `gh` (já autenticada nas sessões do Claude e no runner), atrás de um executor injetável (`enxame/gh.py`).
- Estado em JSON dentro de `estado/`, versionado neste repositório: cada rodada da Cabeça termina com commit do estado.

## Módulos

| Módulo | Responsabilidade | FR |
|---|---|---|
| `quadro.py` | Lacunas, ondas, transições, planejamento | 001, 002, 007 |
| `reivindicacoes.py` | + `lacuna_id`, `renovada_em` | 003 |
| `gh.py` | Executor e operações do GitHub | 004 |
| `verificador.py` | Monta o `ResultadoDoPR` só com números | 005 |
| `portoes.py` | + veto `metrica-ausente` | 005 |
| `fila.py` | Persistência em `estado/fila.json` | 006 |
| `rodada.py` | Orquestra a rodada, seco por padrão | 008 |
| `estado.py` | Monta `estado.json` a partir do quadro, fila e reivindicações | 009 |
| `escritorio.py` + `escritorio/modelo.html` | Página pixel art com o estado embutido | 009 |
| `log.py` | Linhas em `estado/LOG.md` | 010 |

## Constitution Check

- **I** Nada é escrito no Sentinel além de branches, PRs, comentários e merges feitos pelo `gh`. ✔
- **II** Cada módulo tem teste; `gh` é simulado por executor falso. ✔
- **III** Sem dependências. ✔
- **IV** `proibidos` continua valendo em reivindicação e portão. ✔
- **V** Métrica ausente = veto. ✔
- **VI** `rodada`, `onda` e `fila` só escrevem com `--executar`. ✔
- **VII** `conferir-areas` na CI. ✔
- **VIII** Um merge por rodada; merge só com CI verde. ✔

## Prova na CI

Workflow `testes` deste repositório: testes unitários, exemplos da CLI e `conferir-areas` contra o Sentinel atual. O comportamento contra o GitHub real só é provado depois de D1 e D2.
