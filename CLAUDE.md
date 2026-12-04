# Instruções para o Claude neste repositório

- Responda em português do Brasil.
- Este repositório coordena o enxame. O código que evolui fica em `joaopaulosistemas/sentinel`; aqui só entram mudanças da própria coordenação.
- Toda funcionalidade nova tem teste unitário em `tests/`. Rode `python -m unittest discover -s tests -t .` antes de dizer que passou.
- Só biblioteca padrão do Python: nada de dependências novas sem o João pedir.
- Ao corrigir apontamentos de auditoria, corrija em vez de argumentar.
- Commit e push só quando o João pedir.
- Os papéis estão em `.claude/agents/`. A Cabeça é a única que integra, e só ela mexe nos arquivos quentes do Sentinel.
