# Parecer da Cabeça: L-001 (versão 18edb0aecc37)

Em 2026-12-04T16:12:20.151905+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-001`; para rejeitar: `python -m enxame rejeitar L-001 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `env LC_ALL=C.UTF-8 PATH=/tmp/bench/venv/bin:/usr/local/bin:/usr/bin:/bin python3 scripts/testar-pacote.py audit-rules/packs/core-security`
- passou: `env LC_ALL=C.UTF-8 python3 scripts/verificar-regras.py`
- passou: `env LC_ALL=C.UTF-8 PATH=/tmp/bench/venv/bin:/usr/local/bin:/usr/bin:/bin python3 -m unittest discover -s scripts -p test_*.py`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- falso_positivo_antes

## O que o trabalhador declarou não ter verificado

- Validação OWASP Benchmark (só números do script): cmdi ficou igual, 0,190 antes e depois (TPR 0,846, FPR 0,656); recall 85,7% e FP 41,4% agregados iguais aos da base medida localmente com Opengrep v1.30.0. O ganho só apareceu no treino (cmdi 0,453 -> 0,531, FP 35 -> 30, TPR 100% mantido). Medição local com Opengrep v1.30.0 e Semgrep 1.172.0, não na CI. Os 16 FP de treino via new Test().doSomething(...) (chamada opaca ao taint intraprocedural), 8 de lista com remove/get(i), 3 de switch constante e 2 da regra genérica sentinel-command-injection não foram tratados. Não rodei mvn test/PackToolTest (Java/Quarkus só na CI). duplicacao_pct = 0,0 com jscpd fixado do repo, mas o único .java alterado é de tests/, que o jscpd ignora. Versão do core-security/pack.yml não foi subida (fora da reivindicação; LOG.md e PLACAR.md são arquivos quentes e não foram tocados). Campo commit das métricas = base 70677b7, pois a mudança não está commitada na cópia.
