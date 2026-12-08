# Parecer da Cabeça: L-056 (versão 4ccb30e65f8a)

Em 2026-12-08T06:14:24.487344+00:00.

**Devolvida ao trabalhador.** Vetos:

- [testes-falharam] L-056: os testes da proposta falharam ou não foram rodados.

## Testes rodados na cópia

- FALHOU: `cd /home/claude/sentinel-enxame/trabalho/L-056/audit-api && mvn -q test -Dtest='EvidenceTest'`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct
- prova_vermelha

## O que o trabalhador declarou não ter verificado

- Maven NÃO rodou: repo1.maven.org é bloqueado pela política do proxy desta sessão (403 'no rule allows this host'), ~/.m2 vazio; não há jars de Jackson 3 (tools.jackson) nem JUnit locais. Portanto: compilação, EvidenceTest (3 testes novos e os antigos) e a prova vermelha não foram executados. Não declarei --prova-vermelha porque o comando Maven falharia por infraestrutura, o que seria prova falsa. Verificado só com o JDK: DocumentBuilder com as mesmas features lança SAXParseException para '<report><class name="a/B"' e aceita '<report name="x"></report>'. Raciocínio da prova vermelha: hoje PlanChecks.run/jacocoXml devolvem vazio e EvidenceAnalyzer:91 faz read.add, logo a nota seria 'leu 1: plano.json' e os dois testes novos falham. Testes antigos (EvidenceTest:212-213 e :249) não foram alterados: run(String) e jacocoXml(String) continuam tolerantes; só o EvidenceAnalyzer usa parse/parseJacocoXml. Métricas (metricas-enxame.py/benchmark) não medidas: a mudança não toca regras. Lições aprendidas: docs/licoes-aprendidas.md não existe.
