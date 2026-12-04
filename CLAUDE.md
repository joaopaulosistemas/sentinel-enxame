# Instruções para o Claude neste repositório

- Responda em português do Brasil.
- Este repositório coordena o enxame. O código que evolui fica em `joaopaulosistemas/sentinel`; aqui só entram mudanças da própria coordenação.
- **O Sentinel é intocável.** Nenhum agente cria branch, abre PR, comenta, faz push ou merge no Sentinel. O enxame clona o Sentinel em `trabalho/L-NNN/` (push bloqueado), testa ali e entrega uma proposta em `propostas/L-NNN/` (patch, testes, métricas). O João aprova ou rejeita; aplicar uma proposta aprovada no Sentinel só quando ele pedir.
- Toda funcionalidade nova tem teste unitário em `tests/`. Rode `python -m unittest discover -s tests -t .` antes de dizer que passou.
- Só biblioteca padrão do Python: nada de dependências novas sem o João pedir.
- Ao corrigir apontamentos de auditoria, corrija em vez de argumentar.
- Commit e push só quando o João pedir.
- Os papéis estão em `.claude/agents/`. A Cabeça confere os portões das propostas; quem aprova é o João.
