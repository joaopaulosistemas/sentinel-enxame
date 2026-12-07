# Parecer da Cabeça: L-036 (versão 758f34e102c2)

Em 2026-12-06T07:53:23.497351+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-036`; para rejeitar: `python -m enxame rejeitar L-036 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-036-harness/rodar.sh /home/claude/sentinel-enxame/trabalho/L-036`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit 5/Quarkus nao rodam aqui: o SarifAnalyzerTest real (35 testes, 9 novos) rodou so no harness javac com stubs (Jackson 3 adaptado sobre Jackson 2, CDI, JPA, MicroProfile) e um Runner proprio; sem a correcao 7 dos 9 novos falham (2 negativos passam, como esperado). FindingConfidenceTest, RemediationCatalogTest e Iso25010Test nao compilam no harness (dependem de Quarkus/PackRegistry): conferidos so por leitura, nenhum deles usa SARIF e os testes existentes do SarifAnalyzer nao afirmam cveId nulo. Sem metricas de recall/FPR (Semgrep ausente); mudanca nao toca regras. Efeito em producao: achados SARIF com CWE passam a ter confianca HIGH em FindingConfidence.otherwise e link CWE em RemediationCatalog; ISO 25010 so muda para categoria DEPENDENCY.
