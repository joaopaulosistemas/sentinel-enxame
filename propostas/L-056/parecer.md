# Parecer da Cabeça: L-056 (versão 4ccb30e65f8a)

Em 2026-12-11T17:15:44.969247+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-056/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-056/audit-api && JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64 mvn -B -ntp -q test -Dtest=EvidenceTest`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Ambiente: o audit-api compila em Java 25 (OpenPDF 4) e a sessão só tinha JDK 21 ('invalid target release: 25'); instalei openjdk-25-jdk-headless pelo apt do Ubuntu e os comandos usam JAVA_HOME=/usr/lib/jvm/java-25-openjdk-amd64. Quem reexecutar precisa desse JDK. Rodado: EvidenceTest 20/20 verde com a correção; prova vermelha (main 8c54784 limpa + só o EvidenceTest novo) falha em 2 testes pelo motivo esperado ('leu 1: plano.json' e 'leu 1: jacoco.xml' em vez de 'ignorou 1: ... (não foi possível ler)'). NÃO verificado: mvn -B -ntp verify completo (API e CLI) e testes @QuarkusTest. AuditOrchestrationServiceTest falha com 6 failures + 1 error tanto com a correção quanto na main limpa 8c54784 (mesmas asserções, ex.: :178 expected 4 but was 3; :361 cancelar), logo é pré-existente ou do ambiente e não desta mudança; não investiguei a causa (fora da área). docs/evolucao/LOG.md do Sentinel não foi atualizado (arquivo compartilhado, fora dos caminhos reivindicados): a entrada fica para a subida. Métricas (metricas-enxame.py, benchmark-owasp com Semgrep) não medidas: a mudança não toca regras e semgrep.dev é bloqueado pelo proxy. Lições aprendidas (M-002, métricas sem número): não se aplicam a esta lacuna, que não mexe em regras.
