# Parecer da Cabeça: L-019 (versão 24368cc5ea61)

Em 2026-12-06T06:52:25.545631+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-019`; para rejeitar: `python -m enxame rejeitar L-019 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `python3 -m unittest discover -s deploy/helm/testes`
- passou: `python3 -c "import yaml;yaml.safe_load(open('.github/workflows/ci.yml'))"`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- Job imagens no GitHub Actions real não rodou. helm indisponível aqui (get.helm.sh bloqueado pelo proxy): 10 dos 16 testes do chart (renderização e kubeconform) foram pulados localmente; só os 6 estáticos rodaram. kubeconform v0.8.0 baixado e SHA-256 conferido contra o CHECKSUMS oficial, mas não executado sobre o chart. kubeconform -strict busca esquemas no GitHub em tempo de execução (precisa de rede na CI). A guarda contra testes pulados (grep de skipped) foi só lida, não exercitada na CI. Se o chart já falhar no -strict, o job vai ficar vermelho na primeira rodada.
