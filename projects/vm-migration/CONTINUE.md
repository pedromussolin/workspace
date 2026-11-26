Status: rascunho
Data: 04/11/2026
Tags:

# Continuar em outro chat

Leia antes: o `CLAUDE.md` da raiz, o `CLAUDE.md` desta pasta, a tabela de Tarefas do `README.md` e o `decisions.md`.

## Onde parei

### 26/11/2026 — editor livre do Consultar API e handoff

Handoff desta sessão: `~/projects/.workspace-private/projects/vm-migration/HANDOFF-20261126-api-request-editor.md`;
ler inteiro antes de agir. Está fora do Git; o caminho alternativo mantém o arquivo em uma área
gravável nesta sessão. O próprio handoff contém os comandos para atualizar/verificar sua coleta.

T60 e T61 registradas em `decisions.md`: endpoint e corpo digitados livremente, sem descobrir
rotas ou gerar campos pelo openapi. Variáveis de blocos anteriores aparecem para seleção e
inserem uma referência no campo em edição, inclusive no endpoint e no corpo, como as operações
nos blocos de cálculo. O shared deve reconhecer a estrutura e resolver os valores na execução.
Nenhuma sintaxe de referência foi escolhida; o contrato do editor livre é a nova D19.

Continuam T57 (mapeamento salvo) e T58 (Calcular data/hora). T55 e T56 ficam como histórico
substituído nos pontos de descoberta e formulário. D14 e D18 foram ajustadas ao novo desenho;
D15 a D17 seguem abertas. O contrato local e a GMUD anteriores precisam ser reconciliados.
Pedido atendido somente com documentação: nenhuma implementação, alteração de branches dos
serviços ou escrita no Jira. Não iniciar implementação ao retomar sem novo pedido do usuário.

Sincronização do workspace indisponível nesta sessão: `git pull` falhou por permissões na
configuração do SSH. Confirmar commits locais e sincronização antes de continuar.

### 25/11/2026 — revisão do Consultar API e variáveis

Histórico: descoberta e formulário via openapi foram substituídos pelas T60 e T61 em 26/11.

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

1. Ler o handoff de 26/11 inteiro e conferir o estado local; a sessão encerrou após documentação.
2. Usar T60/T61 com T57/T58 mantidas. Detalhar D19 (editor/referências) e revisar D14 a D18;
   reconciliar contrato local, GMUD e tarefas. Implementar somente após novo pedido do usuário.
3. Quando autorizado, adaptar requisições livres, variáveis e mapeamento no shared/BFF/front;
   preservar definições existentes. A descoberta via openapi não é mais requisito.
4. Reavaliar dados/filtros das rotas do platform-cessao (TS-5729/5730/5731) e data-lake-api
   (TS-5742/5743/5732), mantendo a D5. O novo editor não cria dados ausentes nas APIs.
5. Antes de publicar, revisar branches, migration e descrições dos cards pelo `/card`; preservar
   status sincronizados até movimentação explícita. Resolver a sincronização SSH do workspace.

### Histórico

1. **05/11:** começar a tarefa 01 (inventário da EC2), primeiro a data de saída do Rafael e a
   sessão de passagem com ele. O inventário serve também à tarefa 13 da Artemis V2.
2. Com o inventário, quebrar o trabalho em tarefas (`tasks/NN-*.md`) e fechar D1 e D2.
