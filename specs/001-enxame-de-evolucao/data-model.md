# Modelo de dados

## `estado/quadro.json`

```json
{
  "ondas": [
    { "numero": 1, "status": "aberta", "branch": "evolucao/onda-1", "aberta_em": "ISO-8601", "pr_main": null, "fechada_em": null }
  ],
  "lacunas": [
    {
      "id": "L-001", "titulo": "Reduzir falso positivo de SQLi em JPA", "area": "regras-precisao",
      "eixo": "precisao", "prioridade": 1, "status": "backlog", "onda": null, "agente": null,
      "pr": null, "sha_vetado": null,
      "historico": [ { "em": "ISO-8601", "de": null, "para": "backlog", "motivo": "criada" } ]
    }
  ]
}
```

- `prioridade`: 1 (maior) a 5.
- `status` da onda: `aberta` → `fechando` (PR para a `main` aberto) → `fechada`.
- `status` da lacuna: ver FR-001.

## `estado/fila.json`

```json
{ "itens": [ { "pr": 142, "lacuna": "L-001", "area": "regras-precisao", "agente": "trabalhador-regras-precisao", "sha": "abc…", "entrou_em": "ISO-8601" } ] }
```

## `estado/reivindicacoes.json`

Como na linha de base, mais `lacuna_id` (opcional) e `renovada_em` (opcional; quando existe, o prazo conta a partir dela).

## `estado/estado.json` (escritório)

`versao`, `atualizado_em`, `onda`, `agentes` (`id`, `nome`, `area`, `status`, `lacuna`, `pr`), `fila` (`posicao`, `pr`, `area`), `metricas` (`mergeados`, `na_fila`, `backlog`, `em_andamento`), `eventos` (últimos 50).

Status de agente: `aguardando-vaga`, `planejando`, `codando`, `aguardando-ci`, `na-fila`, `mergeado`, `vetado`.
