# Parecer da Cabeça: L-021 (versão e2bc3a1b6b97)

Em 2026-12-04T17:03:08.813346+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-021`; para rejeitar: `python -m enxame rejeitar L-021 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash ../../L-021-harness/rodar.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit real (mvn bloqueado): DependencyCyclesTest rodou no harness javac trabalho/L-021-harness (stubs de JUnit, sem Quarkus); vermelho antes da correção em trabalho/L-021-harness/vermelho-sem-correcao.txt (4 falhas)
- DependencyCyclesAnalyzer (consumidor) e o fluxo Quarkus real não foram executados; a API pública de DependencyCycles não mudou
- recall_validacao e falso_positivo: Semgrep ausente (e a mudança não é regra Semgrep); duplicacao_pct: jscpd não instalado
- Heurística: curinga não-static cujo último nome começa com maiúscula é tratado como classe aninhada (convenção Java); pacote com nome maiúsculo fora do padrão seria mal classificado
