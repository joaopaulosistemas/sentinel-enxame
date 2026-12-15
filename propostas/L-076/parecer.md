# Parecer da Cabeça: L-076 (versão b34a4006056c)

Em 2026-12-15T05:25:33.175780+00:00.

**Devolvida ao trabalhador.** Vetos:

- [falso-positivo-subiu] L-076: falso positivo subiu 0.2 pontos.

## Testes rodados na cópia

- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-076/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-076/audit-rules/packs/core-security`
- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 TESTAR_PACOTE_MOTOR=semgrep python3 /home/claude/sentinel-enxame/trabalho/L-076/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-076/audit-rules/packs/core-security`
- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-076/scripts/paridade-motores.py /home/claude/sentinel-enxame/trabalho/L-076/audit-rules/packs`
- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-076/scripts/verificar-regras.py`
- passou: `PATH=/root/.local/bin:$PATH LC_ALL=C.UTF-8 bash /home/claude/sentinel-enxame/trabalho/L-076/scripts/auditar-sentinel.sh`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Falso positivo de validação sobe 21,4 -> 21,6 (recall 90,2 -> 90,9; categoria xss: TPR 96->100%, FPR 23->25%). Medido localmente com Opengrep v1.30.0 (SHA do Dockerfile) --taint-intrafile, BenchmarkJava 6fa3c606; não investiguei caso a caso (conjunto de validação).
- CI do Sentinel, Maven (testes Java que carregam os pacotes) e build Docker não rodados; duplicação (jscpd) não medida.
- docs/evolucao/LOG.md não atualizado (fora dos arquivos permitidos à vaga).
- Limites da regra, não cobertos: append encadeado (out.append("x").append(p)), new PrintWriter(response.getOutputStream()), writer em campo atribuído em outro método, stream em variável cujo receptor não tem nome de resposta; variável reatribuída para outro writer depois de getWriter() ainda é apontada.
