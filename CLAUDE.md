# Instruções para o Claude neste repositório

- Responda em português do Brasil.
- Este repositório coordena o enxame. O código que evolui fica em `joaopaulosistemas/sentinel`; aqui só entram mudanças da própria coordenação.
- **A main do Sentinel é só do João.** Nenhum agente faz merge, push na `main`, fecha PR ou aprova review no Sentinel. O enxame clona o Sentinel em `trabalho/L-NNN/` (push bloqueado), testa ali e entrega uma proposta em `propostas/L-NNN/` (patch, testes, métricas). O João aprova ou rejeita. A única escrita no Sentinel é a **subida**, e só quando o João mandar subir: `python -m enxame subir L-NNN --executar` empurra o branch `enxame/L-NNN` e abre um PR em rascunho para a `main`; `python -m enxame veredito L-NNN --comentar` lê a CI do PR e comenta se vale a pena. O merge é sempre do João.
- Toda funcionalidade nova tem teste unitário em `tests/`. Rode `python -m unittest discover -s tests -t .` antes de dizer que passou.
- Só biblioteca padrão do Python: nada de dependências novas sem o João pedir.
- Ao corrigir apontamentos de auditoria, corrija em vez de argumentar.
- Commit e push só quando o João pedir.
- Os papéis estão em `.claude/agents/`. A Cabeça confere os portões das propostas; quem aprova é o João.
