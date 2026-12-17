# Parecer da Cabeça: L-078 (versão f5a279666ff4)

Em 2026-12-17T06:18:31.936746+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-078/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `env PATH=/tmp/claude-0/-home-claude/61375c38-0f88-545c-85f3-687cceaaecaa/scratchpad/bin:/usr/bin:/bin python3 /home/claude/sentinel-enxame/trabalho/L-078/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-078/audit-rules/packs/core-security`
- passou: `env PATH=/tmp/claude-0/-home-claude/61375c38-0f88-545c-85f3-687cceaaecaa/scratchpad/bin:/tmp/claude-0/-home-claude/61375c38-0f88-545c-85f3-687cceaaecaa/scratchpad/venv/bin:/usr/bin:/bin python3 /home/claude/sentinel-enxame/trabalho/L-078/scripts/paridade-motores.py /home/claude/sentinel-enxame/trabalho/L-078/audit-rules/packs`

## Métricas sem número (não medidas nesta sessão)

- nenhuma

## O que o trabalhador declarou não ter verificado

- Base: a cópia tem a L-077 (PR 519 aberto, fora da main) aplicada em commit LOCAL; o patch contém só a L-078 e depende da L-077 ser mesclada antes. Validação do OWASP Benchmark (Opengrep 1.30.0 com --taint-intrafile, SHA conferido, BenchmarkJava 5131fb4): recall 90,2 e falso positivo 21,4 antes e depois, ou seja, sem ganho e sem perda no benchmark; o 'antes' é a base com a L-077, medido aqui e não na CI. Paridade com Semgrep 1.172.0 em todos os pacotes (1370 achados iguais).
- Limites do sanitizador (sondados): (1) o dado usado DENTRO do próprio ramo de falha, antes do throw/return, deixa de ser acusado (by-side-effect; o mesmo já acontece em sentinel-taint.yml); (2) 'if (!x.contains(o)) throw' vale para qualquer receptor, inclusive coleção ou texto que venha do usuário; (3) regex limpa só se for literal ou constante com letras, dígitos, _ @ - e classes disso: com espaço, ponto, barra ou classe negada continua acusando; (4) não cobre condição composta (o == null || ...), Pattern.matches nem Pattern.matcher.
- Continuam marcando de propósito os avisos sintáticos sentinel-sql-concatenado-executado, sentinel-command-injection (concatenação) e sentinel-command-injection-variable (exec de variável, mesmo validada). sentinel-taint.yml não foi alterado e ainda aceita matches(".*") como limpeza em sentinel-taint-sql-parametro-http e sentinel-servlet-path-traversal (sugiro lacuna própria). XSS fora (L-076). Maven, Docker, dashboard e a entrada no docs/evolucao/LOG.md não verificados/não feitos (fora dos arquivos permitidos).
