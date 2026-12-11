# Parecer da Cabeça: L-051 (versão c728c28e3f4f)

Em 2026-12-11T17:15:44.969247+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-051/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `cd /home/claude/sentinel-enxame/trabalho/L-051 && python3 -m unittest discover -s /home/claude/sentinel-enxame/trabalho/L-051/deploy/carga/testes`
- passou: `cd /home/claude/sentinel-enxame/trabalho/L-051 && python3 -m unittest discover -s /home/claude/sentinel-enxame/trabalho/L-051/deploy/helm/testes`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_depois
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- k6 não está instalado aqui: o script nunca rodou contra uma API real; os limites (p(95)<500 global e audits, p(95)<200 health, rate<0.01) são proposta inicial sem medição e o README pede ajuste após a primeira execução. Sintaxe do JS conferida só com node --check (não com k6 inspect). Rodar no CI exige workflow novo em .github/: fora desta lacuna, decisão do João. Nome da rede do docker-compose no README (sentinel_default) depende da pasta do projeto; o README manda conferir com docker network ls. Entrada em docs/evolucao/LOG.md do Sentinel NÃO incluída: a reivindicação foi vetada (arquivo-quente, só a Cabeça mexe); a Cabeça precisa acrescentá-la na subida. Comando de aceite sem -t . (a pasta testes não é pacote), igual à convenção de deploy/helm/testes. Métricas do enxame (recall, FP, duplicação) não medidas: a mudança não toca regras nem código Java/TS; mvn e npm não rodados pelo mesmo motivo.
