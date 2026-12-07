# Parecer da Cabeça: L-028 (versão 5e4b3b939bd3)

Em 2026-12-06T07:51:24.314024+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-028`; para rejeitar: `python -m enxame rejeitar L-028 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `bash ../L-028-harness/rodar.sh`
- passou: `python3 -m unittest discover -s deploy/helm/testes -t deploy/helm/testes`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit/Quarkus reais nao rodam aqui (teste compilado e executado por javac com stubs); injecao CDI do DataSource (javax.sql.DataSource do Agroal) e do ConfigProperty sentinel.version nao verificadas em runtime; helm ausente: testes de renderizacao do chart ficaram skipped, so o values.yaml foi conferido; build Docker e cluster nao testados; sentinel.version nao foi acrescentada ao application.properties (usa o padrao 1.0.0 da anotacao, sobrescrevivel por env SENTINEL_VERSION)
