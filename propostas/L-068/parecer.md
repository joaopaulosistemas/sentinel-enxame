# Parecer da Cabeça: L-068 (versão 39253f4db1ba)

Em 2026-12-11T17:24:32.701666+00:00.

**Passou nos portões e entrou na peneira.** Só sobe ao stage se estiver entre as melhores: a nota e as razões ficam em `propostas/L-068/merito.md` e o ranking em `stage/PENEIRA.md`.

## Testes rodados na cópia

- passou: `/tmp/claude-0/-home-claude/444cec03-899d-5ab6-8d8d-fb774ffc8a0c/scratchpad/testar-quarkus.sh`
- passou: `python3 /home/claude/sentinel-enxame/trabalho/L-068/scripts/verificar-regras.py`

## Métricas sem número (não medidas nesta sessão)

- recall_validacao_antes
- recall_validacao_depois
- falso_positivo_antes
- falso_positivo_depois
- duplicacao_pct

## O que o trabalhador declarou não ter verificado

- recall_validacao e falso_positivo: benchmark-owasp.py exige achados do OWASP Benchmark (Java) e o gabarito em audit-rules/calibracao/, que o trabalhador não pode ler; a regra é de .properties (CWE-798) e não deveria mexer no Benchmark Java, mas não foi medido. duplicacao_pct: jscpd não instalado (e só .yml/.properties mudaram, fora das extensões medidas). Opengrep não instalado: testar-pacote.py rodou com Semgrep 1.189.0 (a CI usa Opengrep) e paridade-motores.py não rodou. Calibração em repositórios reais não rodada (efeito sobre os .properties do próprio Sentinel: 0 achados antes e depois). Chaves de teste: oidc.token.issuer/audience/age/lifespan-grace/refresh-expired/header, token-state-manager.split-tokens, credentials.client-secret.method/value, credentials.jwt.secret/key-id, token-state-manager.encryption-secret e authentication.verify-access-token foram tiradas da memória do caçador e minha, sem documentação oficial no clone para conferir; valem como casos de configuração (não) secreta, não como afirmação de chave oficial. smallrye.jwt.token.header já não era acusada (regra só olha prefixo quarkus.), entra como ok de regressão. Perda de recall aceita por desenho: chave cujo último segmento não indica segredo (ex.: quarkus.x.token.foo=literal) deixa de ser acusada; valor numérico em chave secreta (password=123456) continua acusado de propósito (não excluí número/URL do valor, só booleano, para não perder senha numérica). Maven/JUnit e dashboard não rodados (nada de Java/TS mudou). docs/evolucao/LOG.md fora do patch (arquivo quente).
