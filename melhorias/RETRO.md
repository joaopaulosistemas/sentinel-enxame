# Retrospectiva do enxame (onda 15)

Em 2026-12-17T06:18:31.936746+00:00.

## O que medimos

- Lacunas: 81 (77 começadas) · tempo de ciclo médio 4.3 h (amostra 74)
- O João decide em média em 19.4 h (máx 70.3 h); 1 no stage, 1 na peneira, 2 descartadas
- Retrabalho: 14.3% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 6}
- Vetos por código: {'testes-falharam': 4, 'nao-aplica-na-main': 1, 'falso-positivo-subiu': 1}
- O João aprovou 97.3% das propostas que decidiu (73 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 16 de 92 despachos
- Vereditos da CI: {'neutro': 4} (neutro 100.0%, não vale 0.0%)
- Métricas sem número nas propostas (108 entregas): {'recall_validacao_antes': 54, 'falso_positivo_antes': 54, 'recall_validacao_depois': 69, 'falso_positivo_depois': 69, 'regras_sem_teste': 56, 'duplicacao_pct': 69, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- nenhuma nesta retrospectiva

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-003: Veto 'testes-falharam' se repete
