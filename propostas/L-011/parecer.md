# Parecer da Cabeça: L-011 (versão 5f3992b8a48b)

Em 2026-12-04T16:53:25.193208+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-011`; para rejeitar: `python -m enxame rejeitar L-011 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `python3 -m unittest discover -s deploy/helm/testes -v`
- passou: `env HELM=/home/claude/sentinel-enxame/trabalho/L-011-harness/helm KUBECONFORM=/tmp/ferramentas-l011/kc/kubeconform python3 -m unittest discover -s deploy/helm/testes -v`
- passou: `python3 scripts/sincronizar-versao.py --check`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- helm real (helm template/helm lint): binário bloqueado pelo proxy (get.helm.sh e proxy.golang.org 403). A renderização foi feita com um renderizador mínimo em Go stdlib (trabalho/L-011-harness/minihelm, só as funções sprig usadas pelo chart); o job 'Imagens Docker e Helm' da CI do Sentinel roda o helm de verdade.
- kubeconform rodou de verdade (v0.6.7, checksum conferido, -strict, esquemas Kubernetes 1.30.0), mas sobre a saída do minihelm, não do helm.
- Cluster real: subida dos pods, probes respondendo, postgres:16-alpine rodando direto como UID 70 com fsGroup 70 (inclusive volume de instalação antiga) e o nginx do painel com capabilities drop ALL.
- UID do usuário 'audit' da imagem da API: não é fixo no Dockerfile, por isso a API não recebeu runAsNonRoot (documentado em values.yaml).
- recall_validacao, falso_positivo e duplicacao_pct: sem Semgrep/jscpd; a mudança não toca regras nem código de aplicação.
- A CI do Sentinel não roda deploy/helm/testes: incluir no ci.yml fica para quem tem o arquivo (L-015) ou a Cabeça. docs/guia/kubernetes-helm.md (fora da área) não foi atualizado com imageDigest/probes.
