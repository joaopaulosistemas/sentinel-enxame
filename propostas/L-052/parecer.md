# Parecer da Cabeça: L-052 (versão 90c3437cd115)

Em 2026-12-08T06:14:24.487344+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-052/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-052 && PATH=/tmp/claude-0/-home-claude/560ccc59-9421-583f-9ed3-3409b2657915/scratchpad/bin:$PATH python3 /home/claude/sentinel-enxame/trabalho/L-052/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-052/audit-rules/packs/core-spring`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-052 && TESTAR_PACOTE_MOTOR=semgrep python3 /home/claude/sentinel-enxame/trabalho/L-052/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-052/audit-rules/packs/core-spring`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-052 && PATH=/tmp/claude-0/-home-claude/560ccc59-9421-583f-9ed3-3409b2657915/scratchpad/bin:$PATH python3 /home/claude/sentinel-enxame/trabalho/L-052/scripts/paridade-motores.py`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-052 && python3 /home/claude/sentinel-enxame/trabalho/L-052/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- docs/licoes-aprendidas.md não existe nesta rodada. Motores: Opengrep 1.30.0 (fixado em scripts/instalar-opengrep.sh, com --taint-intrafile, como a CI) e Semgrep 1.188.0; os dois passam e concordam (paridade-motores.py). recall_validacao e falso_positivo do OWASP Benchmark não medidos (sem clone do BenchmarkJava; a regra é de @RequestBody do Spring, que o Benchmark servlet não usa, então o impacto esperado é nulo). duplicacao_pct não medido (sem jscpd). Sem Maven/Docker: a mudança é só de regra e teste. Na auto-auditoria do próprio Sentinel a regra não acusa nada nem antes nem depois. A regra passou de languages:[regex] para [java]: arquivo Java que não parseia deixa de ser analisado por ela; @Valid de outro pacote com nome simples (ex.: import próprio chamado Valid) também silencia, como antes.
