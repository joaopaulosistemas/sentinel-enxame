# Parecer da Cabeça: L-058 (versão bd1ae4a6fd70)

Em 2026-12-08T06:25:35.812112+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-058/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-058 && python3 /home/claude/sentinel-enxame/trabalho/L-058/scripts/testar-pacote.py /home/claude/sentinel-enxame/trabalho/L-058/audit-rules/packs/java-cert-sonar`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Rodado com Semgrep 1.188.0 OSS sem --taint-intrafile: Opengrep não instalado (não executei scripts/instalar-opengrep.sh do clone), então o motor da CI não foi exercitado. Sem números de recall/FP: benchmark-owasp --conjunto validacao não rodado (regra de qualidade CERT, fora do benchmark OWASP). Remediação (remediation.yml:37) ajustada só no texto: dizia 'só while'. Efeito colateral aceito: for (...) que não reteste a condição (ex.: for-each sobre itens) também deixa de ser acusado, como while(true); o Semgrep não verifica se o laço retesta a condição. docs/licoes-aprendidas.md não existe.
