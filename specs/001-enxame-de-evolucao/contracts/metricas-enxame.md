# Contrato: métricas `metricas-enxame`

Publicado pela CI do Sentinel (workflow `CI`) em toda execução de branch `enxame/*` e `evolucao/onda-*`, pelo job **Métricas para o enxame**. O JSON abaixo sai em dois lugares:

1. **Anotação do check** (canal principal): `::notice title=metricas-enxame::<json compacto>`. O enxame a lê em `GET repos/{repo}/check-runs/{job_id}/annotations`, porque nas sessões do Claude o download de artefato é barrado pelo proxy.
2. **Artefato** `metricas-enxame` com o arquivo `metricas-enxame.json`, que é só reserva.

O conteúdo:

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
