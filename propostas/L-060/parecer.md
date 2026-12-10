# Parecer da Cabeça: L-060 (versão 90a25dec7a18)

Em 2026-12-10T06:14:05.034255+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-060/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `env -i PATH=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin:/usr/bin:/bin HOME=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/home /tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin/python3 /home/claude/sentinel-enxame/trabalho/L-060/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-060/audit-rules/packs/core-iac`
- passou: `env -i PATH=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin:/usr/bin:/bin HOME=/tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/home /tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv/bin/python3 /home/claude/sentinel-enxame/trabalho/L-060/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Testes rodados com Semgrep OSS (venv no scratchpad, /tmp/claude-0/-home-claude/2449c936-5c27-5d01-9125-87e17f2eb8d3/scratchpad/sgvenv), sem Opengrep e sem --taint-intrafile como na CI; as regras são pattern-regex, então o motor não deve mudar o resultado, mas não foi provado com Opengrep. Medição direta: num pod.yaml com as 6 formas da lacuna, a regra antiga dá 1 achado e a nova dá 6; varrendo todo o Sentinel (sem audit-rules/calibracao e sem tests/) os achados antes e depois são idênticos (2, ambos no próprio arquivo de regras, já existentes). recall_validacao, falso_positivo e duplicacao_pct sem número: o benchmark OWASP lê audit-rules/calibracao (proibido) e é Java, não cobre IaC; metricas-enxame.py também deixou regras_sem_teste sem número. Limites conhecidos e não testados: chave entre aspas (JSON em .yaml, ex.: {"privileged": true}) não casa; booleano entre aspas (privileged: "true") não casa; a alternativa inline exige { ou , antes da chave na mesma linha e ignora linhas que começam com # e o que vem depois de # na linha, mas um # dentro de string antes da chave quebraria a detecção (falso negativo, não positivo). Não há docs/licoes-aprendidas.md no enxame, então nenhuma lição aplicada. pack.yml (version 1.0.4) não foi alterado: fora dos arquivos permitidos.
