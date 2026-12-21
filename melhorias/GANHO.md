# Ganho medido pela CI da main do Sentinel (2026-12-21 08:16 UTC)

Por lote: mesclagens seguidas cancelam a CI dos commits do meio, então o antes é a última CI verde com
métricas antes da leva e o depois a primeira depois dela. Só leitura no GitHub.

**Vereditos por lote:** 0 vale, 4 neutro, 0 não vale, 0 sem número (4 lote(s), 29 lacuna(s) aprovadas achadas na main).

**Defeitos com prova:** 29 de 29 mescladas tinham teste que falhava antes e passa com a mudança (registro da proposta, não da CI da main).

**Acumulado** (antes do primeiro lote medido até depois do último):
- recall (validação): 90.2 → 90.2 (+0.0 ponto(s))
- falso positivo: 23.9 → 21.4 (-2.5 ponto(s))
- duplicação: 0.0 → 0.0 (+0.0 ponto(s))

| Lote | Lacunas | Veredito | Δ recall | Δ falso positivo | Nota |
|---|---|---|---|---|---|
| lote-1 | L-032, L-039 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho (inclui 5 commit(s) de fora do enxame) |
| lote-2 | L-040, L-041, L-042, L-044, L-045, L-047, L-048, L-049, L-043, L-050, L-052, L-054, L-055, L-057, L-058, L-059 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho (inclui 2 commit(s) de fora do enxame) |
| lote-3 | L-063, L-053, L-060 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho |
| lote-4 | L-068, L-069, L-066, L-061, L-056, L-065, L-064, L-051 | neutro | +0.0 | +0.0 | CI verde e nada piorou, mas os números não mostram ganho (inclui 4 commit(s) de fora do enxame) |

Commits de fora do enxame dentro dos lotes (o ganho do lote também é deles):
- lote-1: 3e20cc0517 chore(deps): Bump maven in /audit-api (#449)
- lote-1: 9f13f87ad7 chore(deps): Bump the minor-patch group (#454)
- lote-1: 024419e750 chore(deps): Bump @double-great/stylelint-a11y (#451)
- lote-1: 7d10f17ef3 chore(deps): Bump actions/setup-node from 7.1.0 to 7.2.0 (#450)
- lote-1: 7f730911a3 feat(dashboard): Mesa de decisão, fase 8 (aba Vereditos por regra) (#4
- lote-2: e9603fcc57 ciclo: volta 60 (snyk-labs/java-goof): XSS por ${param} em JSP, :lates
- lote-2: fde1da1945 docs(evolucao): registra as oito correções do enxame no LOG (12.134.0)
- lote-4: f83e645881 chore(deps): Bump the minor-patch group (#508)
- lote-4: 9d7342815b chore(deps): Bump the minor-patch group (#504)
- lote-4: dfbfdccf30 chore(deps): Bump dependency-cruiser in /audit-rules/lint/extras (#507
- lote-4: 809ab828ca chore(deps): Bump the minor-patch group in /audit-api with 2 updates (
