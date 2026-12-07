# Parecer da Cabeça: L-009 (versão 611dbd9ef49c)

Em 2026-12-05T04:12:08.677483+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-009`; para rejeitar: `python -m enxame rejeitar L-009 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-009-harness/rodar.sh /home/claude/sentinel-enxame/trabalho/L-009`
- passou: `sh /home/claude/sentinel-enxame/trabalho/L-009-harness/conferir-vetoed.sh /home/claude/sentinel-enxame/trabalho/L-009`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Build de teste do Quarkus (ArcProcessor#validate) e Maven não rodaram localmente: o Maven Central responde 403 pelo proxy. A correção da devolução (10 fakes com @jakarta.enterprise.inject.Vetoed) foi conferida só por grep (conferir-vetoed.sh, com caso negativo) e pelo harness javac com stub de Vetoed; a ausência de 'Ambiguous dependencies' só a CI real confirma.
- Fora do patch e não tocado (não é desta lacuna): audit-api/src/test/java/com/sentinel/audit/resource/FindingResourceBatchTest.java tem 'static class Fake extends FindingLifecycleService' (bean @ApplicationScoped) sem @Vetoed; se a CI ainda acusar ambiguidade em FindingLifecycleService, é esse arquivo.
- Maven/JUnit 5/Quarkus reais não rodaram; os 5 testes compilam com javac contra as classes reais e stubs mínimos (JUnit, JPA, CDI, Panache, jboss-logging, Jackson 3) em trabalho/L-009-harness/, fora do patch (71 passaram, 0 falharam). SystemTuningService é sombra no harness; SnakeYAML 2.0 do Gradle local; Hibernate/Panache reais não rodaram; overloads do JUnit real não conferidos.
- Métricas de benchmark (recall/FPR) não se aplicam: a lacuna só adiciona testes e corrige RunText.describe.
