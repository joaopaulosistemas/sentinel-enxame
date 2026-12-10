# Retrospectiva do enxame (onda 7)

Em 2026-12-10T16:02:39.898842+00:00.

## O que medimos

- Lacunas: 63 (61 começadas) · tempo de ciclo médio 3.9 h (amostra 60)
- O João decide em média em 11.8 h (máx 46.2 h); 3 no stage, 2 na peneira, 0 descartadas
- Retrabalho: 14.8% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 4}
- Vetos por código: {'testes-falharam': 4}
- O João aprovou 96.7% das propostas que decidiu (58 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 10 de 71 despachos
- Vereditos da CI: nenhum (neutro sem amostra, não vale sem amostra)
- Métricas sem número nas propostas (83 entregas): {'recall_validacao_antes': 52, 'falso_positivo_antes': 52, 'recall_validacao_depois': 56, 'falso_positivo_depois': 56, 'regras_sem_teste': 46, 'duplicacao_pct': 57, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-002: Métricas que quase nunca são medidas
- M-003: Veto 'testes-falharam' se repete
