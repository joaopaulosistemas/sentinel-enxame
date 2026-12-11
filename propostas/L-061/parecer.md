# Parecer da Cabeça: L-061 (versão 9d8a8ce36ed8)

Em 2026-12-11T17:24:32.701666+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-061/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-061/audit-api && JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -q test -Dtest=SarifAnalyzerTest`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Métricas (recall, falso positivo, duplicação, regras sem teste) sem número: Semgrep/Opengrep não instalados e semgrep.dev dá 403 no proxy; scripts/metricas-enxame.py sem benchmark devolveu tudo nulo, então não passei --metricas-depois. Suíte completa do audit-api (mvn test): 1342 testes, só falham AuditOrchestrationServiceTest (7, conhecido), RulePlaygroundServiceTest (6) e PackToolTest (2), os três com as mesmas falhas na main limpa 8c54784 (Semgrep ausente no PATH). Não rodei mvn verify completo (audit-cli, empacotamento), nem o dashboard, nem SARIF real de CodeQL ponta a ponta (só SARIF montado no teste conforme a spec 2.1.0). toolComponent referenciado só por name/guid (sem index) não é resolvido: cai na busca por id no driver e nas extensões. docs/evolucao/LOG.md fica para a Cabeça (arquivo quente). Mudei também SarifFlow.java: o relativeUri que a lacuna cita (~564-578) foi movido para lá na main de hoje; declarado na reivindicação R-L061-1. Lição M-002 (métricas) aplicada só como declaração aqui: não deu para medir.
