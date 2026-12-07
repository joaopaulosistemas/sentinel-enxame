# Parecer da Cabeça: L-034 (versão 780a6805bfe4)

Em 2026-12-06T07:52:21.283990+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-034`; para rejeitar: `python -m enxame rejeitar L-034 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash ../../L-034-harness/rodar.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/Quarkus/Hibernate Validator reais nao rodaram (sem rede para o Maven Central): o teste passou num harness javac com stubs de jakarta.validation cujo validador so entende @Size, @NotBlank e @NotNull; o Validation real, o ParameterMessageInterpolator e o 400 real do resteasy nao foram exercitados; CI do Sentinel nao rodou
