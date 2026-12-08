# Parecer da Cabeça: L-057 (versão 3c6a16e6d032)

Em 2026-12-08T06:14:24.487344+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-057/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `bash /tmp/claude-0/-home-claude/560ccc59-9421-583f-9ed3-3409b2657915/scratchpad/harness/rodar.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- mvn -q test -Dtest=RunTextTest NAO rodou: o proxy recusa repo1.maven.org (403, política, não 429) e não há ~/.m2 local. Verificação substituta: javac/java compilando o RunText.java e o Finding.java reais da cópia com stubs das anotações jakarta.persistence e um main (HarnessL057) que replica as asserções dos dois testes JUnit novos; vermelho antes (400/2500), verde depois (300/2000, reticências). O RunTextTest em si (JUnit 5) não foi compilado nem executado.
- Métricas (metricas-enxame.py, benchmark-owasp.py) não rodadas: mudança de backend sem efeito em regras; recall/FP não se aplicam.
- docs/licoes-aprendidas.md não existe no sentinel-enxame; nenhuma lição aplicada.
