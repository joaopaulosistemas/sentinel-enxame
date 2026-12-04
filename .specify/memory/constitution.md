# Constituição do sentinel-enxame

Princípios que valem para toda spec, plano e tarefa deste repositório. Eles herdam a constituição do Sentinel (`joaopaulosistemas/sentinel`, `.specify/memory/constitution.md`) naquilo que se aplica à coordenação.

## Princípios

### I. Fora do Sentinel
Toda a maquinaria do enxame (agentes, reivindicações, quadro, fila, portões, estado, escritório) vive aqui. No Sentinel entram só os PRs de evolução e, quando o João decidir, os ajustes de CI que o enxame precisa para medir.

### II. Teste junto com o código (inegociável)
Toda funcionalidade nova nasce com teste unitário em `tests/`. Chamadas ao GitHub passam por um executor injetável, para serem testadas sem rede.

### III. Só biblioteca padrão
Python 3.10 ou mais novo, sem dependências externas. Nada para instalar na máquina do João.

### IV. Treino e validação separados
Nenhum agente toca `audit-rules/calibracao/` do Sentinel. Os números do conjunto de validação só chegam ao enxame pela CI, pelo Verificador.

### V. Honestidade nos números
Portão sem número conta como veto. O LOG registra o que foi verificado e o que não foi.

### VI. Seco por padrão
Todo comando que muda o GitHub ou os arquivos de estado roda em modo de simulação, a menos que receba `--executar`.

### VII. Um dono por arquivo
Cada caminho do Sentinel tem no máximo uma área dona. Arquivos quentes só a Cabeça mexe. `conferir-areas` roda na CI.

### VIII. Mudanças pequenas e reversíveis
Merge só com CI verde. Perguntar ao João antes de apagar dados, mexer em `.github/` do Sentinel ou qualquer ação irreversível.
