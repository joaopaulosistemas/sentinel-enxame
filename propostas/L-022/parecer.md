# Parecer da Cabeça: L-022 (versão dc9609e323a4)

Em 2026-12-04T17:01:16.374236+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-022`; para rejeitar: `python -m enxame rejeitar L-022 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash ../../L-022-harness/rodar.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit real (mvn bloqueado): os testes rodaram com harness javac + stubs (trabalho/L-022-harness), não com o Surefire
- recall_validacao e falso_positivo: sem Semgrep e sem o conjunto de validação; o efeito na calibração de arquitetura (scripts/calibracao-arquitetura.sh) não foi medido
- duplicacao_pct: jscpd não rodou
- Quarkus real/build Docker: não exercitados
- Interação com L-013 (import curinga): na base 70677b7 o curinga de biblioteca já não casava; depois da L-013 o filtro de raiz do projeto também cobre o curinga porque age sobre o fqn antes do glob, mas a combinação não foi testada
