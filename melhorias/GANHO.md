# Ganho medido pela CI da main do Sentinel (2026-12-14 19:09 UTC)

Por lote: mesclagens seguidas cancelam a CI dos commits do meio, então o antes é a última CI verde com
métricas antes da leva e o depois a primeira depois dela. Só leitura no GitHub.

**Vereditos por lote:** 0 vale, 3 neutro, 0 não vale, 0 sem número (3 lote(s), 21 lacuna(s) aprovadas achadas na main).

**Defeitos com prova:** 21 de 21 mescladas tinham teste que falhava antes e passa com a mudança (registro da proposta, não da CI da main).

**Acumulado** (antes do primeiro lote medido até depois do último):
- recall (validação): 90.2 → 90.2 (+0.0 ponto(s))
- falso positivo: 23.9 → 23.9 (+0.0 ponto(s))
- duplicação: 0.0 → 0.0 (+0.0 ponto(s))

| Lote | Lacunas | Veredito | Δ recall | Δ falso positivo | Nota |
|---|---|---|---|---|---|
| lote-1 | L-032, L-039 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho (inclui 5 commit(s) de fora do enxame) |
| lote-2 | L-040, L-041, L-042, L-044, L-045, L-047, L-048, L-049, L-043, L-050, L-052, L-054, L-055, L-057, L-058, L-059 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho (inclui 2 commit(s) de fora do enxame) |
| lote-3 | L-063, L-053, L-060 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho |

Commits de fora do enxame dentro dos lotes (o ganho do lote também é deles):
- lote-1: 3e20cc0517 chore(deps): Bump maven in /audit-api (#449)
- lote-1: 9f13f87ad7 chore(deps): Bump the minor-patch group (#454)
- lote-1: 024419e750 chore(deps): Bump @double-great/stylelint-a11y (#451)
- lote-1: 7d10f17ef3 chore(deps): Bump actions/setup-node from 7.1.0 to 7.2.0 (#450)
- lote-1: 7f730911a3 feat(dashboard): Mesa de decisão, fase 8 (aba Vereditos por regra) (#4
- lote-2: e9603fcc57 ciclo: volta 60 (snyk-labs/java-goof): XSS por ${param} em JSP, :lates
- lote-2: fde1da1945 docs(evolucao): registra as oito correções do enxame no LOG (12.134.0)
