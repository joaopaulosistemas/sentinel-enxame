# Lições aprendidas do enxame

A Cabeça e os trabalhadores leem este arquivo antes de agir. Cada lição entrou por uma retrospectiva e foi aprovada pelo João.

- (M-002, 2026-12-11) Estas métricas ficam sem número na maioria das propostas: duplicacao_pct, falso_positivo_antes, falso_positivo_depois, recall_validacao_antes, recall_validacao_depois. Ou o trabalhador passa a medi-las (`--metricas-antes/--metricas-depois`), ou a Cabeça deixa de contar com elas como critério e a CI do PR (job `metricas-enxame`) vira a medida de verdade.
