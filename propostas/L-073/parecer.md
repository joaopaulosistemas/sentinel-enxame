# Parecer da Cabeça: L-073 (versão 063713451e0b)

Em 2026-12-17T14:09:14.307606+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-073/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-073 && JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -pl audit-api '-Dtest=OsvClientTest' test`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-073 && JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -pl audit-api '-Dtest=OsvClientTest,OWASPDependencyAnalyzerTest,ExternalScannersTest,DependencyExtractorTest' test`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Prova vermelha: o clone da main c473e0c com so o OsvClientTest novo da 12 testes e 6 falhas (ex.: esperado 2.13.2.1, veio 2.12.6.1). AuditOrchestrationServiceTest tem 6 falhas e 1 erro IGUAIS na main limpa c473e0c neste ambiente (causa nao investigada; ficou fora do segundo comando). mvn verify completo, PMD/SpotBugs, build Docker e consulta ao OSV.dev real nao rodaram; os JSON de teste sao montados a mao. Recall, falso positivo e duplicacao sem medida (mudanca nao toca regras; jscpd nao rodado). docs/evolucao/LOG.md nao alterado (arquivo quente). A ordem de versoes (ReleaseVersion) e aproximada: nao cobre toda a ordem do Maven, SemVer (-next etc.) nem PEP 440 (post). Sem faixa que contenha a versao, a remediacao passa a dizer 'Ainda sem versao corrigida informada' (texto de OWASPDependencyAnalyzer, fora da area, nao alterado). Ja existente e nao tratado: bestFix pega a maior correcao entre as vulnerabilidades e ignora as que nao tem correcao.
