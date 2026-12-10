# Stage: propostas esperando o CEO

Atualizado em 2026-12-10T12:02:54.275866+00:00. 3 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-063 · WebhookResource (porta pública, sem chave de API) não tem teste de rota: resource/WebhookResource.java:91-118 decide 400, 401, 200 (ping ou evento ignorado) e 202, e nenhum teste referencia a classe (service/AutomationTest.java:123-129 só testa a função de assinatura). Pronto quando WebhookResourceTest com WebhookService substituído (Mockito já em audit-api/pom.xml:125) cobrir: JSON inválido dá 400; assinatura errada dá 401 sem disparar auditoria; ping responde pong; evento diferente de push dá 200 com triggered=0; push válido dá 202. Só teste novo, salvo defeito que o teste revele. Exige JUnit. Fonte: caçador integracao-operacao 08/12

- Área: integracao-operacao · agente: trabalhador-integracao-operacao-1 · onda 6 · versão 9cef84ce1e3c
- Entrou no stage: 2026-12-10T06:02:49.258294+00:00
- Arquivos (1): `audit-api/src/test/java/com/sentinel/audit/resource/WebhookResourceTest.java`
- Testes que passaram: 1/1
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_antes, recall_validacao_depois, falso_positivo_antes, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-063/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-063` ou `python -m enxame rejeitar L-063 --motivo "..."`

## 2. L-053 · sentinel-crossorigin-aberto: o regex (core-security/rules/sentinel-java-extras.yml:262, @CrossOrigin(?!\s*\()|..."\*") acusa Javadoc que só menciona a anotação e não acusa @CrossOrigin() nem @CrossOrigin(maxAge = 3600), em que a origem fica no padrão que a própria mensagem (:264) chama de qualquer site; testes atuais em tests/sentinel-java-extras.java:90-99. Pronto quando ruleid: para () e (maxAge = 3600) e ok: para Javadoc e origins = "${...}" fizerem scripts/testar-pacote.py audit-rules/packs/core-security falhar antes e passar depois; conferir o padrão de origins no Javadoc oficial de @CrossOrigin do Spring e citar na proposta. Não toca remediation.yml (L-043). Fonte: caçador regras-precisao 08/12, medição com Semgrep

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 7 · versão a3fcb08f5a5b
- Entrou no stage: 2026-12-10T06:10:20.935451+00:00
- Arquivos (2): `audit-rules/packs/core-security/rules/sentinel-java-extras.yml`, `audit-rules/packs/core-security/tests/sentinel-java-extras.java`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-053/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-053` ou `python -m enxame rejeitar L-053 --motivo "..."`

## 3. L-060 · Regras K8s de sentinel-compose-k8s.yml perdem o YAML inline: os regex ancorados em ^[ \t]*chave: só aceitam chave no começo da linha; medido com Semgrep 1.188 num pod.yaml com 6 configurações perigosas, só 1 achado saiu (hostPath em bloco). Não casam securityContext: {privileged: true, allowPrivilegeEscalation: true}, runAsUser: "0" com aspas, '- hostPath:' como item de lista, hostPath: {path: /etc} e image: registry.local:5000/app:latest (o [\w./\-]+ não aceita a porta do registro). Pronto quando ~6 ruleid: novos em tests/sentinel-compose-k8s.yml e ok: em tests/sentinel-compose-k8s.negativos.yml ({privileged: false}, registry:5000/app:1.2) fizerem scripts/testar-pacote.py audit-rules/packs/core-iac falhar antes e passar depois. Risco médio (regex mais largo). Fonte: caçador regras-precisao 08/12, medição com Semgrep

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 7 · versão 90a25dec7a18
- Entrou no stage: 2026-12-10T06:14:05.034255+00:00
- Arquivos (3): `audit-rules/packs/core-iac/rules/sentinel-compose-k8s.yml`, `audit-rules/packs/core-iac/tests/sentinel-compose-k8s.negativos.yml`, `audit-rules/packs/core-iac/tests/sentinel-compose-k8s.yml`
- Testes que passaram: 2/2
- Depois: recall de validação None, falso positivo None, duplicação None
- Sem número: recall_validacao_depois, falso_positivo_depois, regras_sem_teste, duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-060/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-060` ou `python -m enxame rejeitar L-060 --motivo "..."`
