# sentinel-enxame

Coordenação do enxame de agentes que evolui o [Sentinel](https://github.com/joaopaulosistemas/sentinel). **A main do Sentinel é só do João:** o enxame testa as mudanças numa cópia local e entrega propostas aqui. O João aprova ou rejeita cada uma. Quando ele manda subir uma proposta aprovada, o enxame abre um PR em rascunho (`enxame/L-NNN`), a CI real do Sentinel roda e o enxame comenta se a subida vale a pena. O merge é sempre do João.

## Como funciona

```
sentinel-enxame (este repo)                       sentinel (só leitura)
┌────────────────────────────────┐                ┌──────────────────────┐
│ Cabeça (rodada)                │◀── clone ──────│ main                 │
│ trabalho/L-NNN  cópia local,   │◀── métricas ───│ CI da main ("antes") │
│                 push bloqueado │                └──────────────────────┘
│ propostas/L-NNN patch+testes+  │
│                 métricas       │── stage ────▶ CEO (João): aprovar / rejeitar
│ estado.json → escritório       │
└────────────────────────────────┘
```

1. A Cabeça roda `python -m enxame rodada --executar` (manual por enquanto; agendada a cada 4h no D3).
2. As lacunas vivem no quadro (`estado/quadro.json`): backlog → planejada → em-andamento → na-peneira → aguardando-aprovacao (stage) → feito (ou devolvida; a que perde a peneira vai para descartada).
   A **peneira** testa várias ideias e deixa chegar ao João só as melhores: cada proposta que passa nos portões recebe uma nota de mérito (0 a 100, com as razões em `propostas/L-NNN/merito.md`); variantes da mesma ideia levam o mesmo nome de disputa (`quadro adicionar --disputa D-1`, `quadro disputar D-1 L-010 L-011`) e só a de maior nota segue; as demais sobem por nota mínima e vagas por rodada (`config/enxame.json`, bloco `peneira`). O ranking fica em `stage/PENEIRA.md`; `python -m enxame peneira` mostra quem subiria agora. Descartar não apaga a proposta: `quadro mover L-NNN backlog` reabre a ideia. A onda é um sprint que existe só no quadro.
3. Cada trabalhador reivindica a lacuna e os caminhos antes de codar (`reivindicar`). Choques de área, arquivos quentes, sobreposição e regra duplicada são vetados.
4. `preparar L-NNN` clona o Sentinel em `trabalho/L-NNN/` com três travas contra escrita: URL de push inválida, hook `pre-push` que recusa tudo e clone raso. O trabalhador coda e testa ali.
5. `propor L-NNN --teste "..."` roda os testes na cópia e grava `propostas/L-NNN/` (`mudanca.patch`, `proposta.json`).
6. A rodada passa os portões só com números (arquivos, testes, métricas) e escreve `parecer.md`. Veto devolve ao trabalhador; sem veto a proposta vai para o **stage**, a pilha do CEO (`stage/PILHA.md`). Métrica que não pôde ser medida fica sem número e aparece como pendência.
7. O enxame não espera o CEO: proposta no stage libera a área e os caminhos reivindicados, a onda fecha com as lacunas no stage e a próxima começa. Duas propostas no stage que mexem no mesmo arquivo aparecem como conflito, para o CEO decidir a ordem.
8. O João, o CEO, decide com `aprovar L-NNN` ou `rejeitar L-NNN --motivo "..."`. Aprovar não muda o Sentinel; rejeitar devolve a lacuna ao trabalhador.
9. A rodada grava o estado, o LOG, a pilha e `escritorio/index.html`, que a Cabeça republica no mesmo link privado do João. No escritório, o CEO fica na sala do meio com a pilha do stage na mesa.

Especificação completa: `specs/001-enxame-de-evolucao/` (Spec Kit) e a constituição em `.specify/memory/constitution.md`.

## Estrutura

| Caminho | O que é |
|---|---|
| `config/enxame.json` | Repositório alvo (só leitura), trabalhadores em paralelo (`trabalhadores_ativos`: 6) e por área (`trabalhadores_por_area`: 2), prazo das reivindicações, limites dos portões |
| `config/areas.json` | Dono de cada pasta do Sentinel (5 áreas), arquivos quentes (só a Cabeça), caminhos proibidos (conjunto de validação) e caminhos que o stage sinaliza ao CEO (CI, autenticação, migração de banco) |
| `config/regras_existentes.json` | Assinaturas (CWE + linguagem + ponto de risco) das regras do Sentinel, geradas pelo `extrair-regras` |
| `enxame/` | Núcleo em Python, só biblioteca padrão |
| `.claude/agents/` | Cabeça, trabalhador e verificador |
| `estado/` | Quadro, reivindicações ativas, estado do escritório e LOG |
| `propostas/` | Uma pasta por lacuna: patch, proposta.json e parecer da Cabeça |
| `stage/PILHA.md` | A pilha do CEO: propostas que passaram nos portões, com testes, métricas, conflitos e o comando para decidir |
| `trabalho/` | Cópias locais do Sentinel (fora do git) |
| `exemplos/` | Modelos de reivindicação e de resultado de proposta |
| `escritorio/` | `modelo.html` (pixel art) e o `index.html` gerado a cada rodada |
| `specs/`, `.specify/` | Especificação, plano, modelo de dados, contrato de métricas e tarefas |

## Subida ao Sentinel (só quando o João mandar)

```bash
python -m enxame subir L-004              # seco: mostra a cadeia (a proposta e as dependências aprovadas)
python -m enxame subir L-004 --executar   # branch enxame/L-004 a partir da main + PR em rascunho
python -m enxame veredito L-004 --comentar  # depois da CI: vale / neutro / não vale, comentado no PR
```

- Só sobe proposta aprovada (`feito`); as dependências aprovadas entram como commits anteriores, e as que a main já tem são puladas.
- O `gh` da subida passa por uma trava (`subida.escrita_da_subida`): lê, abre PR **em rascunho** de `enxame/*` para a `main` e comenta. Merge, fechar PR, review, refs e qualquer PATCH/PUT/DELETE são recusados.
- Veredito: **vale** (CI verde, nada piorou além dos portões, ganho medido), **neutro** (CI verde, nada piorou, sem ganho nos números), **não vale** (CI vermelha ou alguma métrica piorou). O "antes" é a última CI verde da main; sem ela, o que o trabalhador mediu.

## Comandos

```bash
python -m enxame rodada                                       # ensaio seco da rodada da Cabeça
python -m enxame rodada --executar                            # grava o estado (nunca escreve no Sentinel)
python -m enxame quadro adicionar --titulo "..." --area profundidade --prioridade 2
python -m enxame quadro adicionar --titulo "..." --area profundidade --depende-de L-004   # só é planejada depois que o CEO aprovar a L-004
python -m enxame quadro listar --status backlog
python -m enxame onda status
python -m enxame planejar                                     # o que seria despachado agora
python -m enxame reivindicar exemplos/reivindicacao-ok.json   # 0 = liberada, 1 = vetada
python -m enxame renovar R-0001                               # sinal de vida do trabalhador
python -m enxame preparar L-001                               # cópia local do Sentinel, push bloqueado
python -m enxame propor L-001 --teste "python3 scripts/testar-pacote.py ..." --metricas-depois m.json
python -m enxame stage                                        # a pilha do CEO
python -m enxame aprovar L-001                                # CEO
python -m enxame rejeitar L-001 --motivo "..."                # CEO
python -m enxame portoes exemplos/resultado-proposta-ok.json  # 0 = pode ir para o João
python -m enxame escritorio                                   # regenera o index.html a partir do estado
python -m enxame extrair-regras ../sentinel                   # regenera config/regras_existentes.json
python -m enxame conferir-areas ../sentinel                   # falha se um arquivo tiver dois donos ou uma área ficar vazia
python -m unittest discover -s tests -t .
```

Não precisa instalar nada: só Python 3.10 ou mais novo, que já vem no runner do GitHub.

## Antes da primeira onda

- `config/areas.json` foi conferido contra o Sentinel em 2026-12-04: 216 arquivos em Regras e precisão, 44 em Profundidade, 255 em Arquitetura e dashboard, 224 em Backend e qualidade (eixos 4 e 9), 119 em Integração e operação (eixos 3, 5 e 8), nenhum com dois donos. Ficam sem dono de propósito: `scripts/` (a régua de medição), `docs/`, `specs/` e `.specify/`; mudança ali só com pedido à Cabeça.
- Rodar `extrair-regras` de novo a cada onda, porque as regras do Sentinel mudam.
- **Medição local:** recall e falso positivo exigem o OWASP Benchmark com o Semgrep rodando na cópia. Enquanto não der para medir na sessão, essas métricas saem como pendência no parecer, e o "antes" vem da última CI verde da `main` (anotação `metricas-enxame`, lida por REST).
- **Só leitura no GitHub:** `enxame/gh.py` recusa qualquer chamada que não seja leitura, antes de ela chegar ao `gh`.

## Verificação por execução e restrições (relatório de dez/2026)

Baseado em `reports/Engenharia de agentes de IA melhores práticas.md`. Mudanças aplicadas:

- `python -m enxame verificar L-NNN --reexecutar` roda de novo os testes da proposta na cópia e veta (`relato-nao-reproduz`) se o relato do trabalhador não bate. Parecer novo `--parecer incerto --motivo "..."`: a proposta fica no stage com aviso ao João.
- Veto `caminho-sensivel-no-patch` (`.claude/`, `.mcp.json`, `.vscode/`, `.cursor/`, hooks e manifestos): o clone é código não confiável. Exceção só com `propor --excecao caminho-sensivel-no-patch="por quê"`.
- A proposta nova tem de aplicar na `main` **junto** com as que já esperam no stage (`conferir-main` também).
- `estado/STOP` faz a rodada não mexer em nada. `max_devolucoes_por_lacuna` (2) escala ao João na segunda devolução.
- A retrospectiva mede a taxa de aprovação do João e marca "evidência fraca" abaixo de 30 casos.
- Papéis em `.claude/agents/` com `tools`/`disallowedTools`/`maxTurns` no frontmatter; `trabalhadores_ativos` caiu para 4 (1 por área).

## Auto-aperfeiçoamento

Quando uma onda fecha, a rodada roda a **retrospectiva**: mede o ciclo (`python -m enxame retro` mostra sem gravar), grava `melhorias/RETRO.md` e propõe melhorias em `estado/melhorias.json` (`python -m enxame melhorias`). Nada se aplica sozinho: o João roda `python -m enxame melhoria aprovar M-NNN` (ou `rejeitar M-NNN --motivo "..."`). Configuração só muda nas chaves da lista segura (`enxame/retro.py`); lição aprovada vai para `docs/licoes-aprendidas.md`, que a Cabeça e os trabalhadores leem antes de agir. Duas ondas depois, a retro mede o efeito de cada melhoria e propõe reverter a que piorou.


## Leitura direcionada (economia de cota)

Os agentes não leem arquivo grande inteiro. O hook `.claude/hooks/leitura_grande.py`, registrado em `.claude/settings.json`, olha cada Read e cada `cat`/`less`/`head`/`tail`/`sed -n` do Bash: arquivo com mais de 350 linhas só se lê em trecho (`offset` e `limit` até 200 linhas), e `audit-rules/calibracao/` e lockfiles não se leem. A skill `.claude/skills/leitura-direcionada/` explica o caminho (Grep e depois o trecho). Tudo roda no plano Claude, sem API paga.

- `.claude/hooks/leitura_grande.json`: modo (`observar` só registra o que teria negado; `bloquear` nega), limite, caminhos proibidos, arquivos lidos inteiros e dicas por arquivo. Quem muda é o João.
- `estado/leituras/AAAA-MM.jsonl`: uma linha por leitura (ferramenta, alvo, caracteres devolvidos ao modelo), por decisão do hook e por sessão (tokens somados da transcrição). Do Bash só ficam os nomes dos programas, nunca o comando inteiro.
- `python -m enxame leituras [--de AAAA-MM-DD] [--ate AAAA-MM-DD] [--json]`: sessões, mediana de tokens por sessão, caracteres por ferramenta, leituras negadas ou que teriam sido negadas, releituras e os arquivos mais lidos.
- Plano de implantação: uma semana em `observar` (linha de base), uma semana em `bloquear`, comparação. Se a qualidade cair (vetos, mérito, propostas aprovadas), volta para `observar`.
- Qualquer erro do hook libera a leitura: ele nunca trava uma rodada.
