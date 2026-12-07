# Parecer da Cabeça: L-025 (versão b6609d742ef2)

Em 2026-12-06T08:14:19.960474+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-025`; para rejeitar: `python -m enxame rejeitar L-025 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `python -m unittest /home/claude/sentinel-enxame/trabalho/L-025/scripts/test_testar_pacote.py`
- passou: `python /home/claude/sentinel-enxame/trabalho/L-025/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-025/audit-rules/packs/core-security`
- passou: `python /home/claude/sentinel-enxame/trabalho/L-025/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-025/audit-rules/packs/java-cert-sonar`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Testes do motor (--taint-intrafile) agora entram no patch em scripts/test_testar_pacote.py: 16 testes passando com Opengrep v1.30.0 (8 antigos + 8 novos, via PATH=/tmp/og). Os 13 pacotes com tests/ foram rodados à mão (só core-security e java-cert-sonar nesta rodada), não pela CI. Rodada na CI real (Semgrep 1.172.0 do pip + Opengrep 1.30.0) não feita; paridade-motores.py não rodado. Semgrep OSS não aceita --taint-intrafile (só --pro-intrafile, Pro), por isso o harness usa o Opengrep quando está no PATH e cai para semgrep --test sem a flag (com aviso) quando não está.
