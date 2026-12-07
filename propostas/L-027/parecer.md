# Parecer da Cabeça: L-027 (versão 89d8ede228fd)

Em 2026-12-06T07:52:21.283990+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-027`; para rejeitar: `python -m enxame rejeitar L-027 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-cli && bash /home/claude/sentinel-enxame/trabalho/L-027-harness/rodar.sh 2>&1 | grep -v Picked`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven não roda aqui: os testes passaram em harness javac (Jackson real 2.16.1 do Gradle + stubs mínimos de JUnit; não é JUnit/Maven). AuditCliTest e ReportWritersTest existentes não foram executados; só a compilação do audit-cli inteiro com javac foi conferida. Fluxo --gitlab-codequality ponta a ponta contra servidor simulado não executado (só o parser e o writer). gitlab-ci.yml validado como YAML, mas não executado em GitLab/runner real nem no CI Lint do GitLab. Sem métricas de recall/falso positivo (sem regra nova). docs/integracao/README.md (cita o GitLab numa frase) não foi atualizado: não pertence a nenhuma área; sugestão à Cabeça.
