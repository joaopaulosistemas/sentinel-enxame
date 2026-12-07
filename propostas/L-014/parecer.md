# Parecer da Cabeça: L-014 (versão 4c8a195e730d)

Em 2026-12-04T17:09:56.860631+00:00.

**Pronta para o João.** Portões ok. Para aprovar: `python -m enxame aprovar L-014`; para rejeitar: `python -m enxame rejeitar L-014 --motivo "..."`.

Aprovar não muda o Sentinel: o patch só é aplicado quando o João pedir.

## Testes rodados na cópia

- passou: `bash -c 'cd audit-api && bash /home/claude/sentinel-enxame/trabalho/L-014-harness/rodar.sh com.sentinel.audit.pack.ArchitectureRemediationKeysTest com.sentinel.audit.analyzer.ArchitecturePolicyAnalyzerTest com.sentinel.audit.pack.RemediationCatalogTest com.sentinel.audit.pack.PackLoaderTest com.sentinel.audit.pack.ArchitectureYamlTest com.sentinel.audit.pack.PackRegistryTest'`
- passou: `/tmp/bench/venv/bin/python scripts/verificar-regras.py`
- passou: `/tmp/bench/venv/bin/python -m unittest discover -s scripts -p 'test_*.py'`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois

## O que o trabalhador declarou não ter verificado

- Maven/JUnit: o proxy nega o Maven Central, então a suíte do audit-api não rodou no Maven. Os testes JUnit (ArchitectureRemediationKeysTest novo, ArchitecturePolicyAnalyzerTest, RemediationCatalogTest, PackLoaderTest, ArchitectureYamlTest, PackRegistryTest) rodaram REAIS no harness local trabalho/L-014-harness (fora do patch): javac do código real da cópia com stubs só de JUnit/JPA/CDI/JBoss Logging/MicroProfile/Jackson (stubs da L-007 e L-012 mais assertNull/assertSame/assertThrows/@BeforeEach). Não é o JUnit nem o Maven.
- Mudança de id: os achados de módulo passam de sentinel-arch-module-{internal,cross,cycle} para sentinel-arch-module-{internal,cross,cycle}-<id da regra de módulo> (ex.: -modulos, -escopos, -fatias-features). O id entra na fingerprint (service/Fingerprints.java), então achados de módulo já triados ou suprimidos em auditorias antigas reaparecem como novos uma vez. Prefixos (AreaClassifier 'sentinel-arch-') continuam valendo. Sem migração de dados (fora da área).
- Compatibilidade com outras propostas conferida só no harness, numa cópia temporária com L-007 (core-architecture) + L-012 + L-013 + L-022 aplicadas por cima: os três patches aplicam sem conflito e ArchitectureRemediationKeysTest, ArchitecturePolicyAnalyzerTest (43 ok) e ArchitecturePackCasesTest da L-012 (15 ok) passam. Os sumários de camada do FSD trazem 'Feature-Sliced Design' porque o teste da L-012 exige isso.
- docs/referencia/pacotes-de-regras.md (lista de ids gerados) e docs/evolucao/LOG.md citam os ids antigos sentinel-arch-module-*; ficam fora da área e não foram atualizados. A convenção sentinel-arch-conv-sem-system-out do core-architecture continua sem orientação (core-architecture fica com a L-007).
- recall_validacao e falso_positivo: não medidos (benchmark OWASP com conjunto de validação não rodado); a mudança não toca regra Semgrep. duplicacao_pct 0.0 com o jscpd da própria cópia (audit-rules/lint/jscpd) e os mesmos filtros da CI. Build Docker, Quarkus real e auditoria em projeto real não rodados. Referências das orientações novas reaproveitam só URLs já presentes no repositório (não conferidas por rede: a busca web pediu aprovação e ninguém respondeu).
