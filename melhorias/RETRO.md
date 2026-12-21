# Retrospectiva do enxame (onda 19)

Em 2026-12-21T08:22:22.210708+00:00.

## O que medimos

- Lacunas: 82 (79 começadas) · tempo de ciclo médio 6.9 h (amostra 78)
- O João decide em média em 21.8 h (máx 87.3 h); 2 no stage, 0 na peneira, 3 descartadas
- Retrabalho: 15.2% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 7}
- Vetos por código: {'testes-falharam': 4, 'nao-aplica-na-main': 1, 'falso-positivo-subiu': 1, 'teste-existente-alterado': 1}
- O João aprovou 97.4% das propostas que decidiu (76 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 19 de 97 despachos
- Vereditos da CI: {'neutro': 4} (neutro 100.0%, não vale 0.0%)
- Métricas sem número nas propostas (116 entregas): {'recall_validacao_antes': 54, 'falso_positivo_antes': 54, 'recall_validacao_depois': 71, 'falso_positivo_depois': 71, 'regras_sem_teste': 57, 'duplicacao_pct': 72, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-003: Veto 'testes-falharam' se repete
