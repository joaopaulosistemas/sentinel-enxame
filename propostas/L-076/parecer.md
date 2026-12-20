# Parecer da Cabeça: L-076 (versão b34a4006056c)

Em 2026-12-20T22:19:12.385911+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-076/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-076/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-076/audit-rules/packs/core-security`
- passou: `PATH=/tmp/claude-0/-home-claude/916ba5d8-e00f-5d1c-ab02-e79ab4e010dc/scratchpad/venv/bin:/root/.local/bin:$PATH LC_ALL=C.UTF-8 TESTAR_PACOTE_MOTOR=semgrep /tmp/claude-0/-home-claude/916ba5d8-e00f-5d1c-ab02-e79ab4e010dc/scratchpad/venv/bin/python /home/claude/sentinel-enxame/trabalho/L-076/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-076/audit-rules/packs/core-security`
- passou: `PATH=/tmp/claude-0/-home-claude/916ba5d8-e00f-5d1c-ab02-e79ab4e010dc/scratchpad/venv/bin:/root/.local/bin:$PATH LC_ALL=C.UTF-8 /tmp/claude-0/-home-claude/916ba5d8-e00f-5d1c-ab02-e79ab4e010dc/scratchpad/venv/bin/python /home/claude/sentinel-enxame/trabalho/L-076/scripts/paridade-motores.py /home/claude/sentinel-enxame/trabalho/L-076/audit-rules/packs`
- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-076/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Medição de recall/FP com Opengrep v1.30.0 (SHA do Dockerfile) e --taint-intrafile, mesmo comando da CI, mas BenchmarkJava HEAD 86d670ff clonado agora (não necessariamente o mesmo da CI); a L-076 já mostrou que a local pode divergir da CI. Categoria xss validação: TP 118->123 (vuln 123), FP 26->28 (seguro 112); não investiguei caso a caso (conjunto de validação). Recall 90,2->90,9 (+0,7) e FP 21,4->21,6 (+0,2): dentro da tolerância de 0,3 com recall subindo ao menos o mesmo. Semgrep 1.190.0 (pip, não o da CI) usado para paridade. CI do Sentinel, Maven, build Docker e duplicação (jscpd) não rodados; auditar-sentinel.sh não rodado nesta versão; LOG.md não atualizado (fora dos arquivos permitidos). Prova vermelha: teste novo contra o sentinel-xss.yml da main falha (script na pasta de rascunho). Patch idêntico ao da versão devolvida (mesmo hash b34a4006056c); só mudaram a medição e a prova. Limites da regra: append encadeado, new PrintWriter(response.getOutputStream()), writer em campo atribuído em outro método, stream em variável sem nome de resposta; variável reatribuída a outro writer depois de getWriter() ainda é apontada.
