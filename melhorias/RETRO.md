# Retrospectiva do enxame (onda 11)

Em 2026-12-14T16:02:46.490067+00:00.

## O que medimos

- Lacunas: 74 (71 começadas) · tempo de ciclo médio 4.6 h (amostra 69)
- O João decide em média em 19.0 h (máx 70.3 h); 1 no stage, 0 na peneira, 2 descartadas
- Retrabalho: 12.7% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 4}
- Vetos por código: {'testes-falharam': 4}
- O João aprovou 97.2% das propostas que decidiu (69 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 12 de 84 despachos
- Vereditos da CI: {'neutro': 3} (neutro 100.0%, não vale 0.0%)
- Métricas sem número nas propostas (99 entregas): {'recall_validacao_antes': 54, 'falso_positivo_antes': 54, 'recall_validacao_depois': 64, 'falso_positivo_depois': 64, 'regras_sem_teste': 52, 'duplicacao_pct': 65, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-003: Veto 'testes-falharam' se repete
