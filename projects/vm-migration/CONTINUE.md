Status: rascunho
Data: 04/11/2026
Tags:

# Continuar em outro chat

Leia antes: o `CLAUDE.md` da raiz, o `CLAUDE.md` desta pasta, a tabela de Tarefas do `README.md` e o `decisions.md`.

## Onde parei

### 25/11/2026 — revisão do Consultar API e variáveis

Decisões T55 a T59 registradas em `decisions.md`, com exemplos e impacto no fim do arquivo.
O Consultar API descobre rotas, parâmetros, corpo e respostas pela descrição openapi/swagger;
a env var JSON habilita somente serviços. Sai o catálogo fixo da T13. O usuário preenche
campos tipados e salva na versão da automação o mapeamento das listas JSON para colunas.

Criar o bloco Calcular data/hora, cuja variável pode ser selecionada e inserida no campo em
edição dos blocos seguintes, inclusive no corpo das requisições. A referência é resolvida na
execução e preserva o cálculo relativo das datas.

As D14 a D18 separam os detalhes ainda não aprovados: política de execução das operações,
casos especiais das listas, paginação, escopo/base/fuso/sintaxe das variáveis e prévia SQL.
As T55 a T59 ainda não foram implementadas. O contrato local e a GMUD citados abaixo descrevem
o desenho anterior, até a T54, e precisam ser reconciliados antes da nova implementação.
Os títulos, status e descrições dos cards não foram atualizados por este registro.

### 25/11/2026

Tela Automações implementada nos quatro repositórios, em branches locais por card (commit local
autorizado; sem push, sem upstream). Regra de branch: card independente sai da master atualizada,
dependente herda da branch de que depende. Detalhes, commits e pendências no handoff local
`~/.local/share/workspace/projects/vm-migration/handoff-2026-11-25.md` e no contrato
`~/.local/share/workspace/projects/vm-migration/automations-contract.md`.

- shared: TS-5710 → 5711 → 5709 → {5713 → 5716; 5707 → 5708}; TS-5715 da master.
- data-lake-api: TS-5709 (rota de dias úteis sobre a tabela de calendário do lake).
- BFF: TS-5718. Front: TS-5721 → {5720, 5719}.
- Decisões até a T54 (escolhas da implementação aceitas). GMUD atualizada; o deploy de 25/11 não
  cabe: faltam as rotas de consulta do platform-cessao e do data-lake-api e a D5.
- Pedido em aberto, não executado: mover para "Em homologação" os cards implementados que estão
  com o Heitor na sprint atual, pelo `/card`.
- Sync com o Jira (25/11): os implementados da sprint atual (TS-5707, 5708, 5709, 5710, 5715,
  5718) já estão em validação; TS-5711, 5713, 5716, 5719, 5720 e 5721 estão fora da sprint, em
  "a fazer". Prazo das TS-5738, 5751, 5754 e 5755 é 25/11.

### 04/11/2026

Projeto criado com o contexto: o Rafael Frankl sai da empresa e as telas, rotinas e ferramentas
que ele fez para o time de operações na EC2 de automações passam para o Pietro Nett. A liquidação
do Mercato Libero, na mesma máquina, foi para a Artemis V2 (tarefa 13 de lá), só do sistema em
diante; a chegada dos dados (arquivos, transformação, carga) o Pietro decide com o time, ainda sem
projeto. Nada mapeado ainda; implementação fora de escopo por enquanto.

## Branches e worktrees

Locais, sem upstream (25/11): no apl-shared-service, `feature/TS-5710-motor-automacoes`,
`-5711-blocos-de-dados`, `-5709-calendario-dias-uteis`, `-5713-gatilho-dias-uteis`,
`-5716-disparar-email`, `-5707-consultar-api`, `-5708-catalogo-de-consultas`,
`-5715-email-unico-com-anexos`; no data-lake-api, `feature/TS-5709-calendario-dias-uteis`; no BFF,
`feature/TS-5718-automacoes`; no front, `feature/TS-5721-tela-automacoes`,
`-5720-paineis-dados-automacoes`, `-5719-conexoes-automacoes`.

## Próximo passo

1. Usar as T55 a T59 como desenho vigente e detalhar as D14 a D18; reconciliar o contrato local
   e a GMUD antes de implementar ou publicar o novo desenho.
2. Adaptar descoberta, requisições, mapeamento e variáveis no shared, BFF e front; conferir os
   schemas das rotas de origem e a disponibilidade da descrição de cada serviço.
3. Reavaliar a cobertura de dados das rotas do platform-cessao (TS-5729, 5730, 5731) e do
   data-lake-api (TS-5742, 5743, 5732), mantendo a D5. A descoberta substitui o catálogo fixo,
   mas não produz filtros ou dados que as APIs existentes não ofereçam.
4. Integrar as branches na ordem dos conflitos, revisar e ensaiar a migration no sandbox antes
   da publicação; preservar as definições de fluxo existentes ao adaptar os blocos.
5. Atualizar pelo `/card` as descrições antigas afetadas pelo novo desenho, preservando os
   status sincronizados até uma movimentação explícita. Nenhuma escrita no Jira foi feita aqui.

### Histórico

1. **05/11:** começar a tarefa 01 (inventário da EC2), primeiro a data de saída do Rafael e a
   sessão de passagem com ele. O inventário serve também à tarefa 13 da Artemis V2.
2. Com o inventário, quebrar o trabalho em tarefas (`tasks/NN-*.md`) e fechar D1 e D2.
