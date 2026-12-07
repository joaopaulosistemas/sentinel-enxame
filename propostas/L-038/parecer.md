# Parecer da Cabeça: L-038 (versão a262f2337633)

Em 2026-12-06T08:08:26.703022+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-038`; para rejeitar: `python -m enxame rejeitar L-038 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-036-harness/rodar.sh /home/claude/sentinel-enxame/trabalho/L-038`
- passou: `sh -c 'sh /home/claude/sentinel-enxame/trabalho/L-038-sem-mudanca.sh 2>&1 | grep -q "2 falharam"'`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit 5/Quarkus nao rodam aqui: SarifAnalyzerTest rodou so no harness javac com stubs (o mesmo da L-036); o segundo --teste e a prova de vermelho: o SarifAnalyzer sem a chamada withFlow reprova exatamente os 2 testes novos que exigem os passos (passam so com a mudanca); o terceiro teste novo e guarda de nao-regressao e passa dos dois lados.
- O patch e INCREMENTAL: a copia tem localmente um commit com os patches das L-036 e L-037 e o .git/enxame-base aponta para ele (hash local, nao existe na main do Sentinel). Aplica na main apenas depois de L-036 e L-037 (a subida aplica a cadeia na ordem; depende_de do quadro lista so L-036 e a L-037 precisa estar aprovada/na main tambem, pois mexe no mesmo SarifAnalyzer). Nao testei a aplicacao do patch sobre a main real depois das duas.
- Sem metricas de recall/FPR (Semgrep ausente); a mudanca nao toca regras. Efeito: a description dos achados SARIF com codeFlow ganha ate 10 linhas 'n. arquivo:linha  codigo' sob 'Caminho do dado:'; description tambem passa a ser cortada em 2000 chars (antes nao era; estouraria a coluna). Texto do passo lido de location.message (spec) ou do proprio passo (Joern real). Nao verificado: renderizacao no dashboard/relatorios e outros consumidores da description.
