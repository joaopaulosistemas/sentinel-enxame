# Parecer da Cabeça: L-081 (versão e49a3f38fc03)

Em 2026-12-21T08:22:22.210708+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-081/merito.md` e o ranking em `stage/PENEIRA.md`.

## Exceções justificadas pelo trabalhador (o João avalia)

- `teste-existente-alterado`: A unica linha de teste trocada e a anotacao do caso antigo resp.addCookie(new Cookie("accountType", "personal")): passou de "ruleid: sentinel-cookie-sem-httponly" para "ruleid: sentinel-cookie-sem-httponly, sentinel-cookie-sem-secure". O teste ficou mais exigente, nao mais fraco: nenhum caso ou assercao foi apagado ou desativado. E o que o criterio de aceite da L-081 pede (addCookie(new Cookie(...)) como ruleid de secure).

## Testes rodados na cópia

- passou: `PATH=/root/l081-tools/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-081/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-081/audit-rules/packs/core-security`
- passou: `PATH=/root/l081-tools/sg/bin:/root/l081-tools/bin:$PATH LC_ALL=C.UTF-8 TESTAR_PACOTE_MOTOR=semgrep /root/l081-tools/sg/bin/python /home/claude/sentinel-enxame/trabalho/L-081/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-081/audit-rules/packs/core-security`
- passou: `PATH=/root/l081-tools/sg/bin:/root/l081-tools/bin:$PATH LC_ALL=C.UTF-8 /root/l081-tools/sg/bin/python /home/claude/sentinel-enxame/trabalho/L-081/scripts/paridade-motores.py /home/claude/sentinel-enxame/trabalho/L-081/audit-rules/packs`
- passou: `PATH=/root/l081-tools/bin:$PATH LC_ALL=C.UTF-8 python3 /home/claude/sentinel-enxame/trabalho/L-081/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Ganho no benchmark: nenhum (recall 90,2 e falso positivo 21,4 antes e depois; o Benchmark não usa essas duas formas de cookie). Medição local com o comando da CI, Opengrep v1.30.0 e BenchmarkJava 86d670ff (HEAD de 18/12); a CI ainda não rodou este patch.
- Maven, dashboard e build Docker não rodados (mudança só em regra YAML e no teste da regra).
- docs/evolucao/LOG.md do Sentinel não atualizado (fora dos arquivos permitidos à lacuna).
- Anotação de um caso antigo mudou (addCookie(new Cookie("accountType",...)) passou de só httponly para httponly e secure), como pede o critério de aceite.
- Limites que ficam: sentinel-cookie-sem-httponly continua sem pegar 'c = new Cookie(...)' (fora da lacuna); setSecure(true) no mesmo bloco antes de uma reatribuição ainda silencia o achado (comportamento anterior do pattern-not-inside).
