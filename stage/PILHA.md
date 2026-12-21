# Stage: propostas esperando o CEO

Atualizado em 2026-12-21T08:22:22.210708+00:00. 2 proposta(s) na pilha, da mais antiga para a mais nova.

Aprovar não muda o Sentinel: o patch só é aplicado quando o CEO pedir.

## 1. L-076 · XSS não vê writer guardado em variável: sentinel-xss.yml:55 só casa $RESP.getWriter().$W(...), então 'PrintWriter out = response.getWriter(); out.println(request.getParameter("q"))' e getOutputStream().print dão 0 achados (medido pelos dois caçadores). Pronto quando os dois casos forem ruleid em tests/sentinel-xss.java (falham hoje) e um PrintWriter de arquivo for ok. Objetivo do João (15/12): mover o benchmark OWASP Java (recall de validação 90,2; falso positivo 21,4). Padrão geral, sem ajustar ao benchmark; não ler calibracao/. A CI roda Opengrep --taint-intrafile: medir com ele (versão e SHA do Dockerfile) e manter paridade com o Semgrep.

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 18 · versão b34a4006056c
- Entrou no stage: 2026-12-20T22:19:12.385911+00:00
- No Sentinel: sem PR
- Arquivos (2): `audit-rules/packs/core-security/rules/sentinel-xss.yml`, `audit-rules/packs/core-security/tests/sentinel-xss.java`
- Testes que passaram: 4/4
- Depois: recall de validação 90.9, falso positivo 21.6, duplicação None
- Sem número: duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-076/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-076` ou `python -m enxame rejeitar L-076 --motivo "..."`

## 2. L-081 · Cookie sem Secure escapa em duas formas: sentinel-java-extras.yml:404-413 só casa 'Tipo c = new Cookie(...)'; 'c = new Cookie(...)' e resp.addCookie(new Cookie(...)) não geram o achado de secure. Pronto quando os dois forem ruleid em tests/sentinel-java-extras.java (falham hoje) e setSecure(true) for ok. Objetivo do João (15/12): mover o benchmark OWASP Java (recall de validação 90,2; falso positivo 21,4). Padrão geral, sem ajustar ao benchmark; não ler calibracao/. A CI roda Opengrep --taint-intrafile: medir com ele (versão e SHA do Dockerfile) e manter paridade com o Semgrep.

- Área: regras-precisao · agente: trabalhador-regras-precisao-1 · onda 19 · versão e49a3f38fc03
- Entrou no stage: 2026-12-21T08:22:22.210708+00:00
- No Sentinel: sem PR
- Arquivos (2): `audit-rules/packs/core-security/rules/sentinel-java-extras.yml`, `audit-rules/packs/core-security/tests/sentinel-java-extras.java`
- Testes que passaram: 4/4
- Depois: recall de validação 90.2, falso positivo 21.4, duplicação None
- Sem número: duplicacao_pct
- Conflita com: nenhuma outra proposta do stage
- Atenção: nada sensível
- Segunda leitura do Verificador: não precisa (nada sensível)
- Detalhes: `propostas/L-081/parecer.md` e `mudanca.patch`
- Decidir: `python -m enxame aprovar L-081` ou `python -m enxame rejeitar L-081 --motivo "..."`
