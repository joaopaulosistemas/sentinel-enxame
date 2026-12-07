# Parecer da Cabeça: L-037 (versão 36e07888682e)

Em 2026-12-06T07:55:16.883905+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-037`; para rejeitar: `python -m enxame rejeitar L-037 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-036-harness/rodar.sh /home/claude/sentinel-enxame/trabalho/L-037`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit/Quarkus reais não rodam aqui: testes executados em harness javac com stubs (Jackson 3 adaptado sobre Jackson 2), compilando o SarifAnalyzer real. Não medidos recall/falso positivo (sem Semgrep/benchmark). Comportamento de asString(default) do Jackson 3 real em nó ausente verificado só via stub.
