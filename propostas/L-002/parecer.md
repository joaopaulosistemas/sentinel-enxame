# Parecer da Cabeça: L-002 (versão 82e9ac7021bd)

Em 2026-12-04T17:04:06.795897+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-002`; para rejeitar: `python -m enxame rejeitar L-002 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `PATH=/tmp/bench/venv/bin:$PATH python3 scripts/testar-pacote.py audit-rules/packs/core-security`
- passou: `PATH=/tmp/bench/venv/bin:$PATH python3 scripts/verificar-regras.py`
- passou: `PATH=/tmp/bench/venv/bin:/home/claude/bin:$PATH python3 scripts/paridade-motores.py`
- passou: `PATH=/tmp/bench/venv/bin:$PATH python3 -m unittest discover -s scripts -p 'test_*.py'`

## Métricas sem número (não medidas nesta sessão)

- nenhuma

## O que o trabalhador declarou não ter verificado

- O FPR do conjunto de VALIDAÇÃO não mudou (pathtraver 71%, trustbound 61%; recall 85.7% e FP 41.4% iguais antes e depois). A melhora só aparece no TREINO (pathtraver FPR 68%->64%; trustbound TPR 72%->86%, FPR 24%). Os falsos positivos do Benchmark vêm de código morto (switch sobre constante, índice de lista após remove) e de fluxo através de método auxiliar da mesma classe (doSomething), que sanitizador genérico não resolve; não escrevi regra para esses idiomas para não decorar o Benchmark.
- Experimento fora do patch e fora da minha área: Opengrep com --taint-intrafile (mais estas regras) levou, na validação, pathtraver FPR 71%->29% e trustbound 61%->44% sem perder TPR; mexe na CI (.github) e na chamada do motor no audit-api/CLI, não verifiquei o custo de tempo nem as outras categorias.
- Benchmark medido localmente com Opengrep 1.30.0 sobre BenchmarkJava cf1a3e9 (a CI clona a ponta da main); testes de regra com Semgrep 1.172.0 do venv /tmp/bench/venv.
- Campo commit das métricas de depois é o sha base 70677b7 (a cópia não tem commit). Duplicação medida com o jscpd de /tmp/bench/jscpd, não com o do lock em audit-rules/lint/jscpd; os arquivos alterados são YAML e testes (ignorados pelo jscpd).
- Não rodei Maven, build Docker, audit-api/Quarkus real nem a CLI com as regras novas; nenhuma alteração em Java de produção. remediation.yml não foi tocado (reivindicado pela L-001); o texto atual já descreve as defesas que as regras passam a aceitar.
