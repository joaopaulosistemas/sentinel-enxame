# Retrospectiva do enxame (onda 13)

Em 2026-12-14T17:21:33.951501+00:00.

## O que medimos

- Lacunas: 74 (73 começadas) · tempo de ciclo médio 4.5 h (amostra 71)
- O João decide em média em 19.0 h (máx 70.3 h); 2 no stage, 1 na peneira, 2 descartadas
- Retrabalho: 12.3% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 4}
- Vetos por código: {'testes-falharam': 4}
- O João aprovou 97.2% das propostas que decidiu (69 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 14 de 88 despachos
- Vereditos da CI: {'neutro': 3} (neutro 100.0%, não vale 0.0%)
- Métricas sem número nas propostas (103 entregas): {'recall_validacao_antes': 54, 'falso_positivo_antes': 54, 'recall_validacao_depois': 66, 'falso_positivo_depois': 66, 'regras_sem_teste': 53, 'duplicacao_pct': 66, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-003: Veto 'testes-falharam' se repete
