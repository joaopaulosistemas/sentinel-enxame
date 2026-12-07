# Parecer da Cabeça: L-008 (versão 59efc8a40e6b)

Em 2026-12-04T16:44:31.732656+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-008`; para rejeitar: `python -m enxame rejeitar L-008 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-008-harness/rodar.sh /home/claude/sentinel-enxame/trabalho/L-008`
- passou: `sh /home/claude/sentinel-enxame/trabalho/L-008-harness/servico/rodar.sh /home/claude/sentinel-enxame/trabalho/L-008`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven: o Maven Central está bloqueado aqui (proxy 403), então nem 'mvn test' nem a compilação completa do audit-api rodaram; a confirmação fica para o CI do Sentinel.
- Os testes rodaram num harness isolado (trabalho/L-008-harness): código real de NewCodeGate, Fingerprints, FindingLifecycleService, ScoringService, FindingMapper, DTOs e modelo, com stubs de anotações JPA/Quarkus/JUnit, dos repositórios Panache (o teste sobrescreve todos os métodos) e do RemediationCatalog. O caso catalogoOrientaPorRegraELinkaIdentificadores foi pulado (precisa dos pacotes YAML/snakeyaml) e não muda com esta proposta.
- Banco real (Hibernate/Postgres) e o endpoint /diff com Quarkus real; o efeito no --fail-on-new do audit-cli (que lê newFindings do /diff) foi deduzido do código, não executado.
- Métricas de benchmark (recall/falso positivo) não se aplicam a esta lacuna e ficaram sem número.
