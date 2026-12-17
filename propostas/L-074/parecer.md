# Parecer da Cabeça: L-074 (versão 2fbc7e9eca11)

Em 2026-12-17T14:15:34.501036+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-074/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-074 && JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -pl audit-api -Dtest=DependencyExtractorTest test`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-074 && JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -pl audit-api '-Dtest=DependencyExtractorTest,OWASPDependencyAnalyzerTest,ExternalScannersTest,SbomWriterTest,AuditExtrasTest' test`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- mvn -pl audit-api test inteiro: 1360 testes, 9 falhas e 6 erros em PackToolTest, AuditOrchestrationServiceTest e RulePlaygroundServiceTest; as mesmas tres classes dao 9+6 na main limpa c473e0c (ambiente sem Semgrep). mvn verify completo (inclui audit-cli), PMD/SpotBugs, build Docker e consulta ao OSV.dev real nao rodaram. Os lockfiles de teste sao montados a mao, nao gerados por yarn/pnpm reais. docs/evolucao/LOG.md nao alterado (arquivo quente). Fora do escopo: pnpm lockfileVersion 5 nao e lido (cai no package.json, como hoje); em monorepo, package.json de subpasta com lockfile so na raiz continua lido pela faixa (mesmo comportamento de hoje com package-lock); com package-lock.json ao lado, yarn.lock e pnpm-lock.yaml sao ignorados. Com as transitivas, projetos grandes podem passar do limite ja existente de 5000 dependencias do OsvClient (so as primeiras sao consultadas). Recall, falso positivo e duplicacao sem medida (nao toca regras).
