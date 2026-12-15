# Parecer da Cabeça: L-077 (versão c9e3c20b9d1a)

Em 2026-12-15T14:19:57.620182+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-077/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `env PATH=/tmp/claude-0/-home-claude/25921e9c-895c-5a17-84d1-55006da1b5ee/scratchpad/bin:/usr/bin:/bin python3 /home/claude/sentinel-enxame/trabalho/L-077/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-077/audit-rules/packs/core-security`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- XSS (sentinel-xss.yml, regras Java) fica de fora por causa da L-076 bloqueada: lá o parseInt/valueOf ainda dispara e precisa de lacuna própria. Recall/falso positivo do conjunto de validação não medidos (benchmark-owasp.py exige arquivo de achados posicional e não rodei o scan na calibração). Cobertura: sentinel-sql-injection, sentinel-command-injection-requisicao, sentinel-ldap-injection, sentinel-xpath-injection, sentinel-taint-sql-parametro-http, sentinel-servlet-path-traversal. As regras sentinel-sql-concatenado-executado e sentinel-command-injection (fonte é a própria concatenação) seguem marcando, de propósito. Medido com Opengrep v1.30.0 (SHA conferido) e paridade com Semgrep 1.189 via paridade-motores.py no pacote core-security (533 achados iguais). Maven/Docker/dashboard não verificados.
