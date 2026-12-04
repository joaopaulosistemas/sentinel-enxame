# sentinel-enxame

Coordenação do enxame de agentes que evolui o [Sentinel](https://github.com/joaopaulosistemas/sentinel). **O Sentinel é intocável:** o enxame só lê o Sentinel, testa as mudanças numa cópia local e entrega propostas aqui. O João aprova ou rejeita cada uma; aplicar uma proposta aprovada no Sentinel só quando ele pedir.

## Como funciona

```
sentinel-enxame (este repo)                       sentinel (só leitura)
┌────────────────────────────────┐                ┌──────────────────────┐
│ Cabeça (rodada)                │◀── clone ──────│ main                 │
│ trabalho/L-NNN  cópia local,   │◀── métricas ───│ CI da main ("antes") │
│                 push bloqueado │                └──────────────────────┘
│ propostas/L-NNN patch+testes+  │
│                 métricas       │── parecer ──▶ João: aprovar / rejeitar
│ estado.json → escritório       │
└────────────────────────────────┘
```

1. A Cabeça roda `python -m enxame rodada --executar` (manual por enquanto; agendada a cada 4h no D3).
2. As lacunas vivem no quadro (`estado/quadro.json`): backlog → planejada → em-andamento → aguardando-aprovacao → feito (ou devolvida). A onda é um sprint que existe só no quadro.
3. Cada trabalhador reivindica a lacuna e os caminhos antes de codar (`reivindicar`). Choques de área, arquivos quentes, sobreposição e regra duplicada são vetados.
4. `preparar L-NNN` clona o Sentinel em `trabalho/L-NNN/` com três travas contra escrita: URL de push inválida, hook `pre-push` que recusa tudo e clone raso. O trabalhador coda e testa ali.
5. `propor L-NNN --teste "..."` roda os testes na cópia e grava `propostas/L-NNN/` (`mudanca.patch`, `proposta.json`).
6. A rodada passa os portões só com números (arquivos, testes, métricas) e escreve `parecer.md`. Veto devolve ao trabalhador; sem veto a proposta espera o João. Métrica que não pôde ser medida fica sem número e aparece como pendência no parecer.
7. O João decide com `aprovar L-NNN` ou `rejeitar L-NNN --motivo "..."`. Aprovar não muda o Sentinel.
8. A rodada grava o estado, o LOG e `escritorio/index.html`, que a Cabeça republica no mesmo link privado do João.

Especificação completa: `specs/001-enxame-de-evolucao/` (Spec Kit) e a constituição em `.specify/memory/constitution.md`.

## Estrutura

| Caminho | O que é |
|---|---|
| `config/enxame.json` | Repositório alvo, nº de trabalhadores, prazo das reivindicações, limites dos portões |
| `config/areas.json` | Dono de cada pasta do Sentinel, arquivos quentes (só a Cabeça) e caminhos proibidos (conjunto de validação) |
| `config/regras_existentes.json` | Assinaturas (CWE + linguagem + ponto de risco) das regras do Sentinel, geradas pelo `extrair-regras` |
| `enxame/` | Núcleo em Python, só biblioteca padrão |
| `.claude/agents/` | Cabeça, trabalhador e verificador |
| `estado/` | Quadro, reivindicações ativas, estado do escritório e LOG |
| `propostas/` | Uma pasta por lacuna: patch, proposta.json e parecer da Cabeça |
| `trabalho/` | Cópias locais do Sentinel (fora do git) |
| `exemplos/` | Modelos de reivindicação e de resultado de proposta |
| `escritorio/` | `modelo.html` (pixel art) e o `index.html` gerado a cada rodada |
| `specs/`, `.specify/` | Especificação, plano, modelo de dados, contrato de métricas e tarefas |

## Comandos

```bash
python -m enxame rodada                                       # ensaio seco da rodada da Cabeça
python -m enxame rodada --executar                            # grava o estado (nunca escreve no Sentinel)
python -m enxame quadro adicionar --titulo "..." --area profundidade --prioridade 2
python -m enxame quadro listar --status backlog
python -m enxame onda status
python -m enxame planejar                                     # o que seria despachado agora
python -m enxame reivindicar exemplos/reivindicacao-ok.json   # 0 = liberada, 1 = vetada
python -m enxame renovar R-0001                               # sinal de vida do trabalhador
python -m enxame preparar L-001                               # cópia local do Sentinel, push bloqueado
python -m enxame propor L-001 --teste "python3 scripts/testar-pacote.py ..." --metricas-depois m.json
python -m enxame propostas                                    # o que espera o João
python -m enxame aprovar L-001                                # João
python -m enxame rejeitar L-001 --motivo "..."                # João
python -m enxame portoes exemplos/resultado-proposta-ok.json  # 0 = pode ir para o João
python -m enxame escritorio                                   # regenera o index.html a partir do estado
python -m enxame extrair-regras ../sentinel                   # regenera config/regras_existentes.json
python -m enxame conferir-areas ../sentinel                   # falha se um arquivo tiver dois donos ou uma área ficar vazia
python -m unittest discover -s tests -t .
```

Não precisa instalar nada: só Python 3.10 ou mais novo, que já vem no runner do GitHub.

## Antes da primeira onda

- `config/areas.json` foi conferido contra o Sentinel em 2026-12-04: 216 arquivos em Regras e precisão, 44 em Profundidade, 255 em Arquitetura e dashboard, nenhum com dois donos. Os demais ficam sem dono e só entram com pedido à Cabeça.
- Rodar `extrair-regras` de novo a cada onda, porque as regras do Sentinel mudam.
- **Medição local:** recall e falso positivo exigem o OWASP Benchmark com o Semgrep rodando na cópia. Enquanto não der para medir na sessão, essas métricas saem como pendência no parecer, e o "antes" vem da última CI verde da `main` (anotação `metricas-enxame`, lida por REST).
- **Só leitura no GitHub:** `enxame/gh.py` recusa qualquer chamada que não seja leitura, antes de ela chegar ao `gh`.
