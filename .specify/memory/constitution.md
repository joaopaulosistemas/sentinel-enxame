# Constituição do sentinel-enxame

Princípios que valem para toda spec, plano e tarefa deste repositório. Eles herdam a constituição do Sentinel (`joaopaulosistemas/sentinel`, `.specify/memory/constitution.md`) naquilo que se aplica à coordenação.

## Princípios

### I. O Sentinel é intocável
Toda a maquinaria e todo o trabalho do enxame vivem aqui. O enxame só lê o Sentinel: clona em `trabalho/L-NNN/` com push bloqueado, testa ali e entrega propostas em `propostas/L-NNN/`. O João aprova ou rejeita cada proposta; nada é aplicado no Sentinel sem ele pedir. O cliente do GitHub é só de leitura.

### II. Teste junto com o código (inegociável)
Toda funcionalidade nova nasce com teste unitário em `tests/`. Chamadas ao GitHub passam por um executor injetável, para serem testadas sem rede.

### III. Só biblioteca padrão
Python 3.10 ou mais novo, sem dependências externas. Nada para instalar na máquina do João.

### IV. Treino e validação separados
Nenhum agente toca `audit-rules/calibracao/` do Sentinel. Os números do conjunto de validação só chegam ao enxame como números (métricas da proposta ou da CI da `main`), lidos pelo Verificador.

### V. Honestidade nos números
Métrica sem número não vira número inventado: fica `null` e aparece como pendência no parecer da proposta, para o João decidir com isso à vista. O LOG e o parecer registram o que foi verificado e o que não foi.

### VI. Seco por padrão
A rodada da Cabeça roda em modo de simulação, a menos que receba `--executar`. Nenhum comando escreve no GitHub.

### VII. Um dono por arquivo
Cada caminho do Sentinel tem no máximo uma área dona. Arquivos quentes só a Cabeça mexe. `conferir-areas` roda na CI.

### VIII. Mudanças pequenas e reversíveis
Proposta só vai para o João com os testes rodados e passando. Perguntar ao João antes de apagar dados ou qualquer ação irreversível.
