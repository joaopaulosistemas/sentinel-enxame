# Parecer da Cabeça: L-072 (versão 467028e02f17)

Em 2026-12-14T17:21:33.951501+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-072/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `env JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -f /home/claude/sentinel-enxame/trabalho/L-072/pom.xml -pl audit-api -Dtest=McpResourceTest -Dsurefire.failIfNoSpecifiedTests=false test`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Lacuna só de teste: não há prova vermelha na main (nenhum defeito revelado, produção intocada). No lugar, três mutações locais temporárias em McpResource.java, todas derrubaram o teste e foram desfeitas: WWW-Authenticate diferente quando o sistema existe (3 falhas), limite do corpo > trocado por >= (1 falha), 429 de chamadas desligado (1 falha). Mutações nos ramos 202 e 429 de erros não foram feitas.
- Só McpResourceTest rodou; mvn verify e a suíte completa do audit-api não. Sem Quarkus no ar: o teste chama o recurso direto (catálogo e repositórios Mockito, McpGateService real), então roteamento, ApiKeyFilter, @PermitAll, injeção CDI e valores padrão de configuração não são exercitados. Tempo de resposta (canal lateral entre sistema existente e inexistente) não medido; o 401 de sistema existente também grava no log de recusa.
- Métricas (recall, falso positivo, duplicação, regras sem teste) não medidas (lição M-002): mudança só de teste, sem Semgrep/jscpd rodados. docs/evolucao/LOG.md do Sentinel não editado, por instrução da Cabeça.
