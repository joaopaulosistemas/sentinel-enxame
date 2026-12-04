# Contrato: artefato `metricas-enxame`

Publicado pela CI do Sentinel (workflow `CI`) em toda execução de branch `enxame/*` e `evolucao/onda-*`, com `actions/upload-artifact`, nome `metricas-enxame`, contendo um único arquivo `metricas-enxame.json`:

```json
{
  "versao": 1,
  "commit": "<sha completo>",
  "recall_validacao": 58.4,
  "falso_positivo": 11.9,
  "regras_sem_teste": [],
  "duplicacao_pct": 1.2
}
```

| Campo | Unidade | Origem no Sentinel |
|---|---|---|
| `recall_validacao` | % de 0 a 100 | Calibração no conjunto de validação (spec 003) |
| `falso_positivo` | % de 0 a 100 | Amostra conferida (spec 003/004) |
| `regras_sem_teste` | lista de ids | `scripts/conferir-cobertura.py` |
| `duplicacao_pct` | % de 0 a 100 | jscpd (`audit-rules/lint/jscpd`) |

Campo ausente ou `null` = número não medido. O Verificador repassa como ausente e o portão veta.
