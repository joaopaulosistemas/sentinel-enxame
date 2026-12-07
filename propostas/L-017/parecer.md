# Parecer da Cabeça: L-017 (versão d560d0710b4e)

Em 2026-12-06T07:06:11.311972+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-017`; para rejeitar: `python -m enxame rejeitar L-017 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `LC_ALL=C.UTF-8 PATH=/tmp/og:$PATH python3 -I scripts/testar-pacote.py audit-rules/packs/core-security`
- passou: `LC_ALL=C.UTF-8 PATH=/tmp/og:$PATH opengrep test --taint-intrafile --config audit-rules/packs/core-security/rules/sentinel-injection.yml audit-rules/packs/core-security/tests/sentinel-injection.java`
- passou: `python3 -I scripts/verificar-regras.py`
- passou: `python3 -I scripts/verificar-separacao.py`
- passou: `python3 -I -m unittest discover -s scripts -p 'test_metricas_enxame.py'`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit e Quarkus real: nada de Java da API foi alterado, só regras YAML e o arquivo de casos; build Docker não rodado. O harness scripts/testar-pacote.py roda sem --taint-intrafile (como na CI): os casos novos do L-017 só ficam vermelhos com a flag, então foram conferidos à parte com 'opengrep test --taint-intrafile' (Opengrep 1.30.0 fixado, no lugar do Semgrep; testar-pacote.py foi usado com um wrapper que remove --metrics=off). Duplicação (jscpd) não medida (sem Node/jscpd aqui): duplicacao_pct = null. Medidas do Benchmark feitas localmente com Opengrep 1.30.0 + --taint-intrafile sobre BenchmarkJava (clone raso atual), mesmos pacotes da CI (core-security, core-persistencia, core-spring, core-quality); o 'antes' é a main 4d59f95 medida pelo mesmo procedimento, não a CI. Trustbound: os 3 falsos positivos novos do treino (00099, 00758, 00835) são lista add/remove(0) com --taint-intrafile (escopo da L-005) e não foram tratados; a detecção (TP) de trustbound não caiu no treino nem na validação.
