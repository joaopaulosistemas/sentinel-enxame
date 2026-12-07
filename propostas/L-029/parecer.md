# Parecer da Cabeça: L-029 (versão edc3916bce87)

Em 2026-12-06T12:25:13.530916+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-029`; para rejeitar: `python -m enxame rejeitar L-029 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `/usr/bin/java -cp /tmp/stub/out com.sentinel.audit.resource.Drv`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct
- prova_vermelha

## O que o trabalhador declarou não ter verificado

- Maven Central bloqueado pelo proxy: mvn test do ApiKeyFilterAuditoriaTest (10 casos, JUnit+Mockito) NAO rodou, nem compilou; so o ApiKeyFilter foi compilado e exercitado contra stubs de jakarta/vertx/jboss (5 de 8 401 logados, sem quebra de linha, sem a chave). Injecao real de @Context HttpServerRequest no Quarkus REST nao verificada (fallback ip=desconhecido). Atras de proxy reverso o IP e o do proxy (X-Forwarded-For deliberadamente ignorado por ser forjavel). Build Docker/Quarkus real nao rodados. Nao e correcao de defeito: sem prova vermelha.
