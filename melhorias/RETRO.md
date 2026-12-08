# Retrospectiva do enxame (onda 5)

Em 2026-12-08T02:06:45.672251+00:00.

## O que medimos

- Lacunas: 57 (50 começadas) · tempo de ciclo médio 4.4 h (amostra 49)
- O João decide em média em 6.0 h (máx 15.2 h); 8 no stage, 2 na peneira, 0 descartadas
- Retrabalho: 16.0% das lacunas começadas voltaram; causas: {'rejeicao-do-joao': 2, 'ci-do-pr': 3, 'portao': 3}
- Vetos por código: {'testes-falharam': 3}
- O João aprovou 95.5% das propostas que decidiu (42 aprovada(s), 2 rejeitada(s)): a distância entre passar nos portões e ser aceita (a METR mediu cerca de 24 pontos entre corretor automático e mantenedor)
- Reivindicações recolhidas: 8 de 58 despachos
- Vereditos da CI: nenhum (neutro sem amostra, não vale sem amostra)
- Métricas sem número nas propostas (61 entregas): {'recall_validacao_antes': 43, 'falso_positivo_antes': 43, 'recall_validacao_depois': 45, 'falso_positivo_depois': 45, 'regras_sem_teste': 37, 'duplicacao_pct': 46, 'prova_vermelha': 3}

## Melhorias novas (esperam o João)

- **M-003** [licao] Veto 'testes-falharam' se repete. 3 devoluções por 'testes-falharam' até aqui. Lição: O veto `testes-falharam` já devolveu 3 propostas. Antes de `propor`, confira o portão `testes-falharam` (`python -m enxame portoes <resultado.json>`) e corrija na cópia em vez de entregar para a Cabeça vetar. Decidir: `python -m enxame melhoria aprovar M-003` ou `melhoria rejeitar M-003 --motivo "..."`.

## Ainda esperando o João

- M-001: A CI do PR reprova o que passou nos portões
- M-002: Métricas que quase nunca são medidas
