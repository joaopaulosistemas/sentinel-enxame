# Parecer da Cabeça: L-062 (versão a048739cee64)

Em 2026-12-08T06:25:35.812112+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-062/merito.md` e o ranking em `stage/PENEIRA.md`.

## Exceções justificadas pelo trabalhador (o João avalia)

- `teste-existente-alterado`: sarifTemEstruturaValidaParaCodeScanning afirmava o comportamento que a lacuna manda corrigir (achado sem arquivo saía como resultado sem locations, que o GitHub não exibe). Mudaram só 3 asserções: 3->2 resultados, e o id sintético/nível do achado sem arquivo passam a ser conferidos na regra e em level(LOW); o resto do teste ficou intacto e o novo teste achadoSemArquivoFicaForaComAvisoESemCaminhoInventado cobre o caso.

## Testes rodados na cópia

- passou: `bash /home/claude/sentinel-enxame/propostas/L-062/harness/run.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- JUnit/Maven NÃO rodou: o proxy recusa repo1.maven.org (403) e não há ~/.m2. Prova feita por harness só com JDK 21 (propostas/L-062/harness/run.sh) que compila TODO o audit-cli/src/main real + o ReportWritersTest real contra um stub mínimo do JUnit 5 (@Test e Assertions) e Jackson 2.16.1 de /opt/gradle-8.14.3/lib (o pom pode usar outra versão; em outra sessão ajuste JACKSON_LIB). Os outros testes do audit-cli (AuditCliTest, CodeQualityWriterTest, ExitCodesTest) não rodaram. Upload real no GitHub Code Scanning não testado. Decisões: (b) achado sem arquivo fica FORA dos results com aviso em invocations[0].toolExecutionNotifications e run.properties.sentinelOmittedWithoutLocation (nenhum caminho inventado; a regra continua em driver.rules); consumidores que exibiam resultado sem localização (VS Code, Azure) deixam de ver esses achados como resultado. Tag security só para category SECURITY (DEPENDENCY não marcada: pode ser licença/obsolescência). Limite de 25.000 regras por run não tratado. Métricas: metricas-enxame.py rodou mas não mediu nada (sem Semgrep/benchmark); mudança não toca regras. Sem docs/licoes-aprendidas.md no repositório.
