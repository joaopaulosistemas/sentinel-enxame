# Parecer da Cabeça: L-069 (versão dcf2bc0c1739)

Em 2026-12-11T17:30:50.638391+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-069/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `/tmp/claude-0/-home-claude/444cec03-899d-5ab6-8d8d-fb774ffc8a0c/scratchpad/testar-iac-L069.sh`
- passou: `env -i HOME=/tmp/claude-0/-home-claude/444cec03-899d-5ab6-8d8d-fb774ffc8a0c/scratchpad PATH=/tmp/claude-0/-home-claude/444cec03-899d-5ab6-8d8d-fb774ffc8a0c/scratchpad/venv-semgrep/bin:/usr/bin:/bin /tmp/claude-0/-home-claude/444cec03-899d-5ab6-8d8d-fb774ffc8a0c/scratchpad/venv-semgrep/bin/python /home/claude/sentinel-enxame/trabalho/L-069/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Desvio do critério literal: o '# ok: sentinel-docker-segredo-em-env' NÃO foi posto em tests/sentinel-dockerfile-extras.dockerfile porque o harness pareia teste e regra pelo nome do arquivo. Com Semgrep isso dá 'rule id mismatch' antes e depois da correção; com Opengrep (o da CI) a anotação de regra de outro arquivo é ignorada e passa antes e depois. Ou seja, nos dois motores esse caso não distingue antes de depois. O caso decisivo foi para tests/sentinel-dockerfile.dockerfile, que é pareado com a regra de ENV: ARG DB_PASSWORD=admin123 e ARG API_TOKEN=abc123456 com 'ok: segredo-em-env' (vermelho na main com as linhas 32 e 34, verde depois), mais 'ruleid' para ENV API_TOKEN abc123456 (forma com espaço). Nenhum ruleid existente foi perdido: a regra de ENV não tinha ruleid em linha ARG. A sintaxe 'ARG NOME valor', sem '=', não é ARG válido no Docker, então a regra de ARG cobre o que a de ENV pegava em ARG. dedup.yml não foi mexido. Medido com Semgrep 1.189 local, sem Opengrep: a CI roda com Opengrep. recall_validacao, falso_positivo e duplicacao_pct ficaram sem número: o benchmark OWASP é Java, não exercita Dockerfile, e o jscpd não foi rodado. Não rodei a calibração (audit-rules/calibracao/), que cita essa regra em baselines e gabaritos; se algum gabarito esperar segredo-em-env numa linha ARG, ele passa a ver só segredo-em-arg. Maven e API não foram rodados: a mudança é só em yml de regra.
