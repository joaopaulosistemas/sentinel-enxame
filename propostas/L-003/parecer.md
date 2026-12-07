# Parecer da Cabeça: L-003 (versão 5c087ecf82a1)

Em 2026-12-04T17:04:06.795897+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-003`; para rejeitar: `python -m enxame rejeitar L-003 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `PATH=/tmp/bench/venv/bin:$PATH python scripts/testar-pacote.py audit-rules/packs/core-security`
- passou: `PATH=/tmp/bench/venv/bin:$PATH python scripts/verificar-regras.py`
- passou: `PATH=/tmp/bench/venv/bin:/home/claude/bin:$PATH LC_ALL=C.UTF-8 python3 scripts/paridade-motores.py`
- passou: `PATH=/tmp/bench/venv/bin:$PATH python3 -m unittest discover -s scripts -p 'test_*.py'`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois

## O que o trabalhador declarou não ter verificado

- Conjunto de validação do OWASP Benchmark não medido, por decisão da Cabeça (só treino): recall_validacao e falso_positivo ficam null antes e depois. Treino com Opengrep 1.30.0: cmdi de 0,453 para 0,484 (FPR 55% -> 52%, 35 -> 33 FP, TPR 100% mantido), média de 0,606 para 0,609. Saíram BenchmarkTest00310 e 00743 (switch sobre constante). BenchmarkTest01353 segue marcado: o switch está num método auxiliar (new Test().doSomething), coisa da profundidade (L-004). BenchmarkTest00897 não é de switch: o ramo escolhido é 'C' (bar = param); é falso positivo por SeparateClassRequest, entre classes, como o 00051 (ficam para a profundidade). A regra genérica sentinel-command-injection deixou de marcar o 00732 (mapa lido pela chave constante), mas o caso segue falso positivo pela -requisicao até a L-001 entrar; o ganho combinado com a L-001 não foi medido. Conflito esperado com a L-001 nos arquivos sentinel-injection.yml e tests/sentinel-injection.java (os trechos são distintos: sanitizador no fim da lista da -requisicao, sanitizador novo na regra genérica e classes novas no fim do arquivo de teste); a ordem de aplicação não foi testada. Remediação não mudou (mensagens e conselho das regras são os mesmos). Não rodados: mvn test, npm test, build Docker, CI real do Sentinel.
