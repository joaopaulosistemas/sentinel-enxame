# Parecer da Cabeça: L-015 (versão e37ba78b5b06)

Em 2026-12-04T17:01:57.926740+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-015`; para rejeitar: `python -m enxame rejeitar L-015 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `python3 -c "import yaml;[yaml.safe_load(open(f)) for f in ('.github/workflows/ci.yml','.github/workflows/medicao.yml')];print('YAML ok')"`
- passou: `python3 -c "import re;ls=[l for f in ('.github/workflows/ci.yml','.github/workflows/medicao.yml') for l in open(f) if re.search(r'\bopengrep --',l)];assert len(ls)==3 and all('--taint-intrafile' in l for l in ls),ls;print('3 chamadas do opengrep com --taint-intrafile')"`
- passou: `bash -c 'set -o pipefail; LC_ALL=C.UTF-8 /home/claude/bin/opengrep --disable-version-check --taint-intrafile --config audit-rules/packs/core-security/rules --json audit-rules/packs/core-security/tests/sentinel-injection.java 2>/dev/null | python3 -c "import json,sys;d=json.load(sys.stdin);assert not d[\"errors\"];print(\"opengrep 1.30.0 aceitou --taint-intrafile:\",len(d[\"results\"]),\"achados\")"'`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- CI do GitHub (jobs benchmark e metricas-enxame do ci.yml e job do medicao.yml) não rodou; a linha do job foi rodada localmente com o Opengrep 1.30.0 sobre o BenchmarkJava clonado
- Gate do job benchmark contra audit-rules/calibracao/benchmark/baseline.json não rodado (não leio calibracao); a média de score do conjunto todos subiu de 0,522 para 0,640 com a opção, então não deve cair
- Duplicação (jscpd) não medida
- Tempo: a varredura do Benchmark passou de 6m33s para 8m26s localmente; timeouts dos jobs são 20 e 25 min, folga não confirmada no runner do GitHub
- Métricas antes/depois medidas localmente com as mesmas regras (base 0cceb2d com L-004), sem e com a opção; o antes não é o da última CI verde da main
