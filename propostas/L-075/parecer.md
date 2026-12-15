# Parecer da Cabeça: L-075 (versão 2304a998e609)

Em 2026-12-15T14:22:35.965025+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-075/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `bash -c 'cd /home/claude/sentinel-enxame/trabalho/L-075 && mvn -B -ntp -q -s /home/claude/sentinel/settings-local.xml -pl audit-cli -Dtest=AuditCliTest test'`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven so resolve com -s /home/claude/sentinel/settings-local.xml (sem ele o reactor falha no quarkus-maven-plugin por proxy). Patch e delta sobre main+L-071 (propostas/L-071/mudanca.patch); a cópia foi rebaseada localmente (commit local + .git/enxame-base) e depende da L-071 aplicada antes. Prova vermelha e de compilacao (sem sleeper/backoff o teste nao compila), nao de comportamento. HttpClient do JDK refaz sozinho um GET derrubado, por isso a queda isolada derruba 2 conexoes. mvn verify completo, PMD/lint e metricas nao rodados. LOG.md nao atualizado (fora dos caminhos permitidos). Timeout por chamada vem da L-071 (DeadlineHttp), nao duplicado.
