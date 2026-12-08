# Parecer da Cabeça: L-054 (versão 045a670760fd)

Em 2026-12-08T06:14:24.487344+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-054/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `java /home/claude/sentinel-enxame/propostas/L-054/ConferirL054.java /home/claude/sentinel-enxame/trabalho/L-054/audit-rules/packs/arq-angular-nx/architecture.yml /home/claude/sentinel-enxame/trabalho/L-054/audit-rules/packs/arq-angular-nx/tests`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven NAO rodou: Maven Central bloqueado pela politica do proxy desta sessao (403 'no rule allows this host'; offline sem cache). ArchitecturePackCasesTest e ArchitecturePolicyAnalyzerTest nao foram executados; a evidencia e o conferidor propostas/L-054/ConferirL054.java, que reproduz ArchConventions.forbidCheck (java.util.regex, MULTILINE) e as conferencias do ArchitecturePackCasesTest (esperado.txt exato, ruleid/ok) so para ui-sem-acesso-a-dados. Rodar na CI: cd /home/claude/sentinel-enxame/trabalho/L-054/audit-api && mvn -q test -Dtest=ArchitecturePackCasesTest,ArchitecturePolicyAnalyzerTest
- Criar tests/ no arq-angular-nx faz o pacote entrar em pacotesComCasos: todoAchadoDosCasosRecebeARemediacaoDoProprioPacote passa a cobri-lo (a remediacao sentinel-arch-conv-ui-sem-acesso-a-dados existe so no proprio pacote, conferido por grep, nao executado).
- Risco medio: muda contagem e score. Antes 4 achados para 1 violacao (comentario + import casando 2x + parametro do construtor); depois 1 (linha do import). Deixa de acusar: HttpClient so em comentario/parametro, re-export 'export { HttpClient } from' e import dentro de comentario de bloco que comece a linha com import continua acusado. Caso positivo existente (pacoteNx..., HttpClient importado na linha 1) segue acusado na simulacao.
- Sem metricas-enxame.json: recall/FP do benchmark OWASP nao mudam (pacote de arquitetura, nao e regra Semgrep) e o script exige Semgrep/jscpd; nao medido. docs/licoes-aprendidas.md nao existe.
