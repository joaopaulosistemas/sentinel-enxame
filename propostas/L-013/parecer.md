# Parecer da Cabeça: L-013 (versão d191472f9cdc)

Em 2026-12-05T04:56:41.763915+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-013`; para rejeitar: `python -m enxame rejeitar L-013 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash ../../L-013-harness/rodar.sh`
- passou: `bash ../L-007-harness/rodar.sh audit-rules/packs/core-architecture`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- JUnit 5 e Maven não rodaram (Maven Central bloqueado): ArchitecturePolicyAnalyzerTest e ArchitecturePackCasesTest rodaram compilados com javac pelo harness trabalho/L-013-harness (stubs de JUnit/Quarkus/CDI/JPA, código de produção real); 'mvn -pl audit-api test' não foi executado
- A falha da CI (ordem dos arquivos no ext4 do runner) foi reproduzida localmente com o teste novo achadosSaemNaOrdemDoCaminhoENaoNaDaListagemDoDisco (vermelho antes da ordenação, verde depois), não no runner do GitHub
- Com mais de MAX_FILES (20.000) arquivos o corte da varredura continua dependendo da listagem do disco (a ordenação vem depois do walkFileTree); não testado
- recall_validacao e falso_positivo não medidos (Semgrep ausente; a mudança não toca regra Semgrep); duplicacao_pct não medida (jscpd indisponível)
- Build Quarkus/Docker real e auto-auditoria do Sentinel não executados
