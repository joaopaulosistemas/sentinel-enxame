# Parecer da Cabeça: L-016 (versão 9e7874159d50)

Em 2026-12-04T17:01:57.926740+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-016`; para rejeitar: `python -m enxame rejeitar L-016 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-016-harness/rodar.sh . /home/claude/bin`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- mvn test/Quarkus real: Maven Central bloqueado; RulePlaygroundServiceTest rodou inteiro (10 testes) por harness javac com stubs de JUnit/CDI/MicroProfile e JsonNode do Jackson 3 adaptado sobre o Jackson 2 (trabalho/L-016-harness)
- Semgrep real: nao instalado; com Semgrep so o teste de linha de comando (sem --taint-intrafile) foi verificado; o teste ponta a ponta do taint exige Opengrep (assumeTrue) e foi rodado com o Opengrep 1.30.0 real
- Metricas (recall/FP do benchmark): benchmark-owasp.py exige Semgrep; a mudanca so afeta o laboratorio de regras, nao a auditoria nem as regras
