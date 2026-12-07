# Parecer da Cabeça: L-012 (versão 7d805bc25f3b)

Em 2026-12-04T16:50:21.389194+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-012`; para rejeitar: `python -m enxame rejeitar L-012 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `cd audit-api && bash /home/claude/sentinel-enxame/trabalho/L-012-harness/rodar.sh`
- passou: `bash /home/claude/sentinel-enxame/trabalho/L-007-harness/rodar.sh audit-rules/packs/core-architecture`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- regras_sem_teste
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- JUnit 5 e Maven não rodaram (Maven Central bloqueado, 403): o ArchitecturePackCasesTest foi compilado com javac contra o código real da cópia (inclusive PackRegistry e TestPacks) e executado por um runner de reflexão (trabalho/L-012-harness/RodarJUnit.java) com stubs mínimos de JUnit (Test, TestFactory, DynamicTest, Assertions), Quarkus, CDI, JPA, MicroProfile e Jackson; fica por confirmar no mvn -B -ntp verify da CI (Java 21 e 25)
- Mutação temporária (desfeita com git checkout): remover linha de esperado.txt de camadas-proibidas, trocar ok:->ruleid: em system-out-permitido/Main.java e ruleid:->ok: em camadas-proibidas/Pedido.java reprovou os dois casos; renomear a chave de remediação sentinel-arch-conv-sem-system-out reprovou o teste de remediação. Feito no harness, não no Maven
- Interação do RemediationCatalog/FindingDeduplicator globais com outros testes na mesma JVM do Surefire: o teste chama TestPacks.registry() antes e depois para reinstalar o catálogo padrão, mas a ordem de execução real do Surefire não foi exercitada
- Métricas: metricas-enxame.py rodou sem Semgrep/benchmark e devolveu tudo null (recall, falso positivo, regras sem teste, duplicação); a mudança é só de teste e README, não altera regra
