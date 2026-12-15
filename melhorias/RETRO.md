# Retrospectiva do enxame (onda 14)

Em 2026-12-15T14:22:35.965025+00:00.

## O que medimos

- Lacunas: 81 (76 começadas) · tempo de ciclo médio 4.4 h (amostra 73)
- O João decide em média em 18.8 h (máx 70.3 h); 2 no stage, 1 na peneira, 2 descartadas
- Retrabalho: 14.5% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 6}
- Vetos por código: {'testes-falharam': 4, 'nao-aplica-na-main': 1, 'falso-positivo-subiu': 1}
- O João aprovou 97.3% das propostas que decidiu (71 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 16 de 91 despachos
- Vereditos da CI: {'neutro': 4} (neutro 100.0%, não vale 0.0%)
- Métricas sem número nas propostas (106 entregas): {'recall_validacao_antes': 54, 'falso_positivo_antes': 54, 'recall_validacao_depois': 68, 'falso_positivo_depois': 68, 'regras_sem_teste': 55, 'duplicacao_pct': 68, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-003: Veto 'testes-falharam' se repete
