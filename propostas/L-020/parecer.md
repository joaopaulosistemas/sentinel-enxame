# Parecer da Cabeça: L-020 (versão 44f73ae2d7d2)

Em 2026-12-06T06:54:42.507903+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-020`; para rejeitar: `python -m enxame rejeitar L-020 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash ../../L-020-harness/rodar.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven não roda aqui: testes executados por harness javac (stubs de JUnit, snakeyaml real), não pelo JUnit/Surefire; ArchitectureAnalyzerTest (service/) existente usa @TempDir/@BeforeEach e não entrou no harness, então não foi reexecutado; ArchitecturePackCasesTest não foi reexecutado (nenhuma regra/caso de pacote mudou); sem métricas de recall/FPR (nenhuma regra YAML tocada); ModuleChecks já tratava curinga Java e TS (regex preguiçosa com (?:\.\*)?), então só ganhou testes de regressão
