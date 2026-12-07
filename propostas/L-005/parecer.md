# Parecer da Cabeça: L-005 (versão 66410e8fd9e1)

Em 2026-12-06T08:19:15.270431+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-005`; para rejeitar: `python -m enxame rejeitar L-005 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-005 && PATH=/tmp/bench/venv/bin:/tmp/og:$PATH python scripts/testar-pacote.py audit-rules/packs/core-security`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-005 && PATH=/tmp/bench/venv/bin:/tmp/og:$PATH python scripts/verificar-regras.py`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-005 && PATH=/tmp/bench/venv/bin:/tmp/og:/home/claude/bin:$PATH python3 scripts/paridade-motores.py`
- passou: `PATH=/tmp/bench/venv/bin:/tmp/og:$PATH opengrep test --taint-intrafile --config /tmp/l005/tp /tmp/l005/tp`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Patch INCREMENTAL: base local = L-024 (propostas/L-024/mudanca.patch commitado na copia, .git/enxame-base aponta para ele); aplica em sequencia depois da L-024 (ja no PR #430) sobre c1ee955, conferido com git apply --check numa arvore limpa. Sem a L-024 nao aplica. Antes e depois medidos com Opengrep 1.30.0 e --taint-intrafile, so numeros: treino cmdi FP 12 -> 0 (TPR 100% mantido, score 0,812 -> 1,000, media 0,762 -> 0,779); validacao cmdi FP 7 -> 0 de 61 seguros, TP 54/65 igual; total validacao recall 90,2% igual, FP 22,7% -> 21,6%. Dos 12 FP de treino, 8 eram de lista (remove(0)+get) e 4 de outra forma que tambem sairam; causa dos 4 nao investigada. Alcance da regex: lista nova e vazia no mesmo metodo, adds primeiro, depois remove(0) (ate 2), get(N) logo em seguida, posicoes 0 a 4; add(i,x), set, sort, reverse, lista recebida de fora, add depois do remove ou leitura distante seguem apontadas (casos de teste). Escopo so cmdi: sentinel-sql-injection tem o mesmo propagador e nao foi alterada. O harness testar-pacote.py roda sem --taint-intrafile (L-025); por isso rodei tambem opengrep test com a flag (copia em /tmp/l005/tp, igual aos arquivos atuais). Nao li audit-rules/calibracao; so contagens agregadas da validacao. Nao rodados: mvn test, npm test, build Docker, Quarkus real, CI real.
