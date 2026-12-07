# Parecer da Cabeça: L-023 (versão 3d466e3ce0f5)

Em 2026-12-06T06:55:56.297402+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-023`; para rejeitar: `python -m enxame rejeitar L-023 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash ../../L-023-harness/rodar.sh`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Maven/JUnit real (mvn bloqueado): os testes rodaram com harness javac + stubs (trabalho/L-023-harness), não com o Surefire
- recall_validacao e falso_positivo: sem Semgrep e sem o conjunto de validação; o efeito na calibração de arquitetura (scripts/calibracao-arquitetura.sh) não foi medido em projetos reais
- duplicacao_pct: jscpd não rodou
- Quarkus real/build Docker: não exercitados
- Escopos TS vêm de tsconfig*.json (chaves de paths) e package.json (name) lidos por regex, sem parser JSON: tsconfig com comentários ou escopo declarado só em nx.json/workspace.json não foi exercitado; sem nenhum escopo conhecido vale o comportamento anterior
- Limitação herdada da L-022: pastas ignoradas pelo coletor (out, test, build...) não contribuem com package para as raízes do projeto
