# Parecer da Cabeça: L-010 (versão 2fd9d0efc966)

Em 2026-12-04T16:46:48.166819+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-010`; para rejeitar: `python -m enxame rejeitar L-010 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `bash /home/claude/sentinel-enxame/trabalho/L-010-harness/rodar.sh .`
- passou: `python3 /home/claude/sentinel-enxame/trabalho/L-010-harness/checar_workflow.py .`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- mvn -pl audit-cli test: Maven Central bloqueado neste ambiente (403 no proxy); os 35 testes JUnit (16 AuditCliTest, 10 ReportWritersTest, 9 ExitCodesTest) rodaram com javac + shim mínimo do Jupiter e Jackson 2.16.1 do Gradle local, não com JUnit 6.1.3/Jackson 2.23 do pom
- PMD/Checkstyle/SpotBugs e o build do fat jar (maven-shade) não rodaram
- Workflow de exemplo não rodou no GitHub Actions real (sem actionlint); conferidos só YAML, ausência de ${{ }} em run: e a política por código de saída em bash
- Métricas de benchmark (recall/falso positivo) não se aplicam a esta lacuna: pendência, sem números
- Fora da área (para a Cabeça): docs/guia/instalacao.md e docs/integracao/github-actions.yml ainda não citam --severity-exit-codes nem o novo exemplo
