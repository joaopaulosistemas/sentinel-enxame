# Parecer da Cabeça: L-026 (versão 3effd606229d)

Em 2026-12-06T07:45:43.478097+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-026`; para rejeitar: `python -m enxame rejeitar L-026 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `python3 .github/workflows/testes/test_ci_metricas_enxame.py`
- passou: `python3 scripts/test_metricas_enxame.py`
- passou: `python3 -c "import yaml;yaml.safe_load(open('.github/workflows/ci.yml'))"`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- GitHub Actions real não rodou: não se viu o job executar em push na main, nem a anotação aparecer no check do commit da main, nem o enxame ler o antes dela (só a leitura em enxame/gh.py foi conferida no código). actionlint não disponível; só YAML válido e o teste de contrato. O cache npm do setup-node depende do package-lock de audit-rules/lint/jscpd (existe) mas o ganho não foi medido. A cópia veio da main c1ee955, não de 4d59f95. Não reaproveitei a varredura do job benchmark: a main passa a rodar uma varredura do Opengrep a mais por push (mesma do PR enxame/*); acoplar por needs/artefato atrasaria o PR e deixaria a main sem dado quando o benchmark é pulado. docs/evolucao/LOG.md (arquivo quente) não foi tocado: a Cabeça registra. O teste ficou em .github/workflows/testes/ porque scripts/ não tem dono de área.
