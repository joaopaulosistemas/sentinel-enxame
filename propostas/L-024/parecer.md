# Parecer da Cabeça: L-024 (versão cb64d4179302)

Em 2026-12-06T07:53:23.497351+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-024`; para rejeitar: `python -m enxame rejeitar L-024 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `PATH=/tmp/bench/venv/bin:/tmp/og:$PATH python scripts/testar-pacote.py audit-rules/packs/core-security`
- passou: `PATH=/tmp/bench/venv/bin:/tmp/og:$PATH python scripts/verificar-regras.py`
- passou: `PATH=/tmp/bench/venv/bin:/tmp/og:/home/claude/bin:$PATH python3 scripts/paridade-motores.py`
- passou: `PATH=/tmp/bench/venv/bin:/tmp/og:$PATH opengrep test --taint-intrafile --config /tmp/tp24 /tmp/tp24`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Base usada: c1ee955 (main após #429, que já contém a L-017); patch conferido com git apply --check numa cópia nova da base, sem conflito. Compatibilidade com o patch da L-017 não conferida porque o PR #425 foi fechado e a L-017 já está na main. Medido com Opengrep 1.30.0 e --taint-intrafile, só números: treino cmdi FP 15 -> 12 (TPR 100% mantido), score cmdi 0,766 -> 0,812, média 0,758 -> 0,762; validação cmdi FP 15 -> 7 de 61 seguros, TP 54/65 igual; total validação recall 90,2% igual, FP 23,9% -> 22,7%. Saíram do treino 00310, 00743 (switch sobre constante) e 01353 (switch em método auxiliar, pegou com a intrafile). Os 12 FP restantes são de -requisicao por outras causas (não investigadas aqui). A parte do mapa na regra genérica não tem efeito medível no treino (nenhum FP vinha da genérica); está coberta só pelos casos de teste. Teste do mapa foi reescrito com new ProcessBuilder("echo " + bar), porque a L-017 passou a excluir ProcessBuilder(String[]) da regra genérica. O harness testar-pacote.py roda sem --taint-intrafile (L-025), por isso o teste com intrafile foi rodado também direto com opengrep test. Durante a medição imprimi por engano o JSON por caso da validação no terminal (não usei nem li para decidir regra; as regras vêm da L-003 original, escrita só com treino). Não rodados: mvn test, npm test, build Docker, Quarkus real, CI real.
