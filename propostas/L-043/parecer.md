# Parecer da Cabeça: L-043 (versão b89609fbe52e)

Em 2026-12-08T06:22:29.851507+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-043/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-043 && python3 -m unittest /home/claude/sentinel-enxame/trabalho/L-043/scripts/test_testar_pacote.py`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-043 && python3 -m unittest -v scripts.test_testar_pacote.RemediacaoDasRegrasError`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- mvn test não rodou (proxy bloqueia repo1.maven.org): PackLoader/RemediationCatalog reais não carregaram o YAML novo; o teste Python reproduz a regra contains de RemediationCatalog.forFinding:41 e o lowercase de PackLoader:434, mas não é o Java
- O critério pedia RemediationCatalog.find(ruleId); esse método não existe (o público é forFinding). O teste é Python em scripts/test_testar_pacote.py (área regras-precisao), já listado no passo de CI ci.yml:129; não há JUnit novo porque RemediationCatalog*Test fica fora da área
- Métricas (recall/FP) não medidas: mudança só acrescenta texto de remediação, não muda detecção; benchmark-owasp não rodou
- O teste usa o id cru da regra; na varredura real o id do Semgrep vem prefixado pelo caminho, o que só pode casar mais chaves, nunca menos
- docs/licoes-aprendidas.md não existe nesta sessão
