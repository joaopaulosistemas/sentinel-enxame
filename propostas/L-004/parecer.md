# Parecer da Cabeça: L-004 (versão 6c7a957932ea)

Em 2026-12-04T16:46:14.306141+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-004`; para rejeitar: `python -m enxame rejeitar L-004 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `bash /home/claude/sentinel-enxame/trabalho/L-004-testes/verificar.sh $PWD`
- passou: `python3 -m unittest discover -s scripts -p 'test_*.py'`

## Métricas sem número (não medidas nesta sessão)

- nenhuma

## O que o trabalhador declarou não ter verificado

- Maven/JUnit: Maven Central bloqueado pelo proxy desta sessão; os JUnit do patch (SastEngineTest: 2 casos novos; SemgrepAnalyzerTest: 2 casos de buildCommand, que passou de private para package-private) NÃO rodaram. SastEngine.java foi compilado com javac e conferido por harness; SemgrepAnalyzer.java e os testes JUnit não foram compilados (dependem de Quarkus/Jackson/JUnit).
- CI do Sentinel: os jobs benchmark e metricas-enxame de .github/workflows/ci.yml chamam o opengrep direto, sem a flag; para a CI medir o mesmo que a produção é preciso acrescentar --taint-intrafile nas duas linhas do opengrep (área integracao-operacao, fora da minha). Os números de depois foram medidos localmente com Opengrep 1.30.0 + --taint-intrafile, mesmos pacotes e comando da CI.
- Laboratório de regras (service/RulePlaygroundService.java, área backend-qualidade) e scripts/paridade-motores.py não usam analysisFlags(): o playground continua sem taint entre métodos e pode divergir da auditoria; a paridade Opengrep x Semgrep segue comparando sem a flag (o Semgrep CE não tem a opção).
- Projetos reais (fora do Benchmark): tempo e memória com --taint-intrafile não medidos; no Benchmark (2740 arquivos) o tempo ficou igual (cerca de 7 a 8 min). Build Docker e Quarkus real não verificados. Joern não foi alterado (ele só cobre caminhos entre arquivos).
- cmdi treino: pela minha contagem eram 17 FPs com new Test().doSomething (a lacuna cita 16); com a flag ficam 8, em parte pela regra genérica sentinel-command-injection, que com a flag passa a seguir argList.add, e ela cria 5 FPs novos. Corrigir isso é na regra (core-security, área regras-precisao, L-003). Saldo cmdi treino: 35 -> 31 FPs, TPR 100% mantido.
