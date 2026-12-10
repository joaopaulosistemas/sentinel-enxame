# Parecer da Cabeça: L-053 (versão a3fcb08f5a5b)

Em 2026-12-10T06:10:20.935451+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-053/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `env -i PATH=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin:/usr/bin:/bin HOME=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/home /tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin/python3 /home/claude/sentinel-enxame/trabalho/L-053/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-053/audit-rules/packs/core-security`
- passou: `env -i PATH=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin:/usr/bin:/bin HOME=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/home /tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin/python3 /home/claude/sentinel-enxame/trabalho/L-053/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Base semântica: no Spring, @CrossOrigin sem origins/originPatterns (nem value) permite todas as origens por padrão (Javadoc oficial de org.springframework.web.bind.annotation.CrossOrigin); o Javadoc NÃO foi conferido online nesta rodada (sem acesso à web). Testes rodaram com Semgrep OSS 1.189.0 (venv no scratchpad), sem Opengrep e sem --taint-intrafile como na CI; a regra é pattern-regex, então o motor não deve mudar o resultado, mas não foi provado com Opengrep. O regex depende de (?m) com ^ (mesmo recurso já usado em sentinel-xss.yml:99). Limites conhecidos e não testados: anotação dentro de bloco /* */ cuja linha não começa com '*' ainda casaria; @CrossOrigin(ORIGENS) com constante posicional não é acusado (tratado como origem definida); valor de atributo com parênteses (ex.: maxAge = calc()) não casa. recall_validacao, falso_positivo e duplicacao_pct sem número: o benchmark OWASP lê audit-rules/calibracao (proibido) e a regra de CORS não está no MAPA_REGRAS. Não há docs/licoes-aprendidas.md no enxame, então nenhuma lição aplicada. Os comandos de teste dependem do venv do Semgrep em /tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv; se o scratchpad for limpo, reinstalar semgrep+pyyaml ali.
