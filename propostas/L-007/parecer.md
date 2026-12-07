# Parecer da Cabeça: L-007 (versão 552e1d3667f6)

Em 2026-12-04T16:41:58.425110+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-007`; para rejeitar: `python -m enxame rejeitar L-007 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `bash /home/claude/sentinel-enxame/trabalho/L-007-harness/rodar.sh audit-rules/packs/core-architecture`
- passou: `/tmp/bench/venv/bin/python scripts/testar-pacote.py audit-rules/packs/core-architecture`
- passou: `/tmp/bench/venv/bin/python scripts/verificar-regras.py`
- passou: `/tmp/bench/venv/bin/python -m unittest discover -s scripts -p 'test_*.py'`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois

## O que o trabalhador declarou não ter verificado

- Maven/JUnit: o proxy da sessão nega o Maven Central (403), então a suíte do audit-api (inclusive ArchitecturePolicyAnalyzerTest) não rodou. Os casos foram verificados por um harness local (trabalho/L-007-harness, fora do patch) que compila com javac o ArchitecturePolicyAnalyzer, o PackLoader e o RemediationCatalog REAIS da cópia, trocando só JPA/CDI/JBoss Logging/MicroProfile/Jackson por stubs mínimos; o caso do teste JUnit existente pacoteEmbutidoDeExemploDetectaAViolacaoTipica foi reproduzido verde nesse harness.
- Nenhum runner na CI exercita audit-rules/packs/core-architecture/tests/: o teste JUnit genérico (sugestão em trabalho/L-007-harness/sugestao-junit/ArchitecturePackCasesTest.java) fica em audit-api/src/test/, fora da área (a reivindicação com ele levou VETO fora-da-area). Precisa de decisão da Cabeça/João.
- testar-pacote.py e regras_sem_teste não enxergam pacotes de arquitetura (só pacotes com rules/ e tests/): o 0 problema(s) e o [] antes/depois não medem estes casos.
- recall_validacao e falso_positivo: não medidos (benchmark OWASP precisa do código do Benchmark e do conjunto de validação); a mudança não toca regra Semgrep nem regra mapeada no benchmark. duplicacao_pct 0.0 com jscpd 5.4.3 e os mesmos filtros da CI, que ignoram **/tests/** (onde estão os casos novos).
- Build Docker, Quarkus real e auditoria em projeto real com o perfil arquitetura-em-camadas não foram rodados; URLs das referências conferidas por WebFetch (curl é bloqueado pelo proxy), exceto maven.apache.org e docs.npmjs.com.
