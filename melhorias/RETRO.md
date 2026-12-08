# Retrospectiva do enxame (onda 6)

Em 2026-12-08T16:06:44.737054+00:00.

## O que medimos

- Lacunas: 63 (59 começadas) · tempo de ciclo médio 4.0 h (amostra 58)
- O João decide em média em 6.5 h (máx 15.2 h); 8 no stage, 3 na peneira, 0 descartadas
- Retrabalho: 15.3% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 4}
- Vetos por código: {'testes-falharam': 4}
- O João aprovou 96.2% das propostas que decidiu (50 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 9 de 68 despachos
- Vereditos da CI: nenhum (neutro sem amostra, não vale sem amostra)
- Métricas sem número nas propostas (78 entregas): {'recall_validacao_antes': 52, 'falso_positivo_antes': 52, 'recall_validacao_depois': 54, 'falso_positivo_depois': 54, 'regras_sem_teste': 45, 'duplicacao_pct': 55, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-002: Métricas que quase nunca são medidas
- M-003: Veto 'testes-falharam' se repete
