# Parecer da Cabeça: L-050 (versão c884f5d69add)

Em 2026-12-08T00:22:51.066295+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-050/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `sh /home/claude/sentinel-enxame/trabalho/L-050-harness/rodar.sh /home/claude/sentinel-enxame/trabalho/L-050/audit-api`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Só rodou com javac/java puro e stubs mínimos de JAX-RS, CDI Instance, SecurityIdentity, MicroProfile Config e JUnit (harness em trabalho/L-050-harness/, fora do patch): Maven Central bloqueado (CONNECT 403), então mvn test, JUnit real e o RuntimeDelegate do RESTEasy (Response.status/getEntity) do Quarkus real não foram verificados. Prova vermelha é por mutação (remove o abortWith FORBIDDEN numa cópia), não por ausência de mudança de produção, pois a lacuna é só teste. Métricas (recall, FP, duplicação) não medidas: sem Semgrep/jscpd; mudança só de teste. docs/licoes-aprendidas.md não existe.
