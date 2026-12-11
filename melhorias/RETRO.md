# Retrospectiva do enxame (onda 10)

Em 2026-12-11T17:30:50.638391+00:00.

## O que medimos

- Lacunas: 74 (69 começadas) · tempo de ciclo médio 4.6 h (amostra 68)
- O João decide em média em 12.4 h (máx 46.2 h); 8 no stage, 2 na peneira, 0 descartadas
- Retrabalho: 13.0% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 4}
- Vetos por código: {'testes-falharam': 4}
- O João aprovou 96.8% das propostas que decidiu (61 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 12 de 82 despachos
- Vereditos da CI: {'neutro': 3} (neutro 100.0%, não vale 0.0%)
- Métricas sem número nas propostas (94 entregas): {'recall_validacao_antes': 53, 'falso_positivo_antes': 53, 'recall_validacao_depois': 62, 'falso_positivo_depois': 62, 'regras_sem_teste': 51, 'duplicacao_pct': 63, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-003: Veto 'testes-falharam' se repete
