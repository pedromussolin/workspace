Status: rascunho
Data: 04/11/2026
Tags: operações, EC2, transição

# Migração das telas de operações

> Nome provisório. A pasta usa o slug em inglês da regra do repositório
> (`vm-migration`); o nome definitivo é a D1 de [decisions.md](decisions.md).

## Visão geral

O Rafael Frankl está saindo da empresa. Numa máquina EC2 (servidor virtual da AWS) dedicada a
ele, a "EC2 de automações", ele construiu telas, rotinas e outras ferramentas que o time de
operações usa no dia a dia. Essas frentes passam para o Pietro Nett, possivelmente com apoio de
outros devs.

- **Problema:** o que roda nessa máquina não está nos repositórios da empresa e só o Rafael
  conhece. Sem ele, quebra sem dono e sem ninguém que saiba consertar.
- **Objetivo:** mapear o que existe, decidir o destino de cada item e levá-lo para um lugar
  mantido pelo time, sem interromper a operação.
- **Fora deste projeto:** a liquidação do Mercato Libero, que roda na mesma máquina mas vai para
  a Artemis V2 (`projects/artemis-v2/tasks/13-mercato-libero-settlement.md`).
- **Fase atual:** implementação das Automações em branches locais; o Consultar API foi revisto
  em 26/11 para URL livre, GET ou POST em qualquer rota, parâmetros sincronizados com a URL
  como no Postman, referências `{{nome}}` e Testar conexão com prévia da tabela (T60 a T78),
  ainda por implementar.

## Tarefas

Uma tarefa por arquivo em `tasks/`; esta tabela é o índice. As tarefas 02 a 12, do envio de
relatórios, ficam no épico "Migração VM" do Jira.

Os títulos e status sincronizados abaixo preservam o histórico do plano. Para implementar o
Consultar API, usar o [desenho vigente das T60 a T88](decisions.md#consultar-api-vigente), com
T57 e T58 mantidas. Substitui o catálogo fixo e a descoberta via openapi. Os detalhes de desenho
do Consultar API estão todos decididos. As rotas de origem ficam só com os dados que faltam
(T81). O ponto de retomada está no [CONTINUE.md](CONTINUE.md).

| # | Tarefa | Status |
|---|---|---|
| 01 | [Inventário da EC2 de automações](tasks/01-ec2-inventory.md) | preenchido, destinos à espera da D2 (16/11) |
| 02 | [Envio de relatórios pela tela Envio de Relatórios](tasks/02-report-sending-plan.md) | planejada (13/11) |
| 03 | [Especificação do catálogo de consultas](tasks/03-query-catalog-spec.md) | a começar |
| 04 | [Rotas de consulta no platform-cessao](tasks/04-cessao-report-queries.md) | a começar |
| 05 | [Posição de ativos no data-lake-api](tasks/05-lake-stock-position.md) | a começar |
| 06 | [Shared: conexão de API e catálogo](tasks/06-shared-api-connection.md) | a começar |
| 07 | [Shared: Origem com consulta e Gerar Arquivo](tasks/07-shared-query-source-and-file.md) | a começar |
| 08 | [Shared: conexão de e-mail e envio](tasks/08-shared-email-destination.md) | a começar |
| 09 | [Shared: calendário, agenda e aviso de falha](tasks/09-shared-calendar-schedule-alerts.md) | a começar |
| 10 | [BFF da tela Envio de Relatórios](tasks/10-bff-report-sending.md) | a começar |
| 11 | [Front da tela Envio de Relatórios](tasks/11-front-report-sending.md) | a começar |
| 12 | [Migração em ondas e desligamento dos scripts](tasks/12-report-migration-waves.md) | a começar |

<!-- ws:items -->
| # | Tarefa | Card | Tipo | Responsável | Status |
|---|---|---|---|---|---|
| 01 | [Inventário da EC2 de automações](tasks/01-ec2-inventory.md) | TS-5706 | Tarefa | dev-a0893bc9a2 | concluída |
| 02 | [Envio de relatórios pela tela Envio de Relatórios](tasks/02-report-sending-plan.md) | TS-5717 | Tarefa | dev-a0893bc9a2 | concluída |
| 03 | [Especificação do catálogo de consultas](tasks/03-query-catalog-spec.md) | TS-5726 | Tarefa | dev-a0893bc9a2 | concluída |
| 10 | [BFF da tela Envio de Relatórios](tasks/10-bff-report-sending.md) | TS-5718 | Nova função | dev-a0893bc9a2 | em validação |
| 13 | [Liquidação do Mercato Libero: absorção pela V2](tasks/13-mercato-libero-settlement.md) | TS-5565 | Tarefa | dev-ae95329f82 | concluída |
| 14 | [Desligar o fechamento de lotes da VM](tasks/14-ts-5738.md) | TS-5738 | Tarefa | dev-ae95329f82 | a fazer |
| 15 | [Desligar o ajuste de produto (PATCH /produto) da VM](tasks/15-ts-5750.md) | TS-5750 | Tarefa | dev-ae95329f82 | a fazer |
| 16 | [Levantar e migrar os alertas do Mercato Libero da VM](tasks/16-ts-5751.md) | TS-5751 | Tarefa | dev-ae95329f82 | a fazer |
| 17 | [Desligar a correção de aptos (reprocessamento) da VM](tasks/17-ts-5752.md) | TS-5752 | Tarefa | dev-ae95329f82 | a fazer |
| 18 | [Desligar a autocorreção do upload da VM](tasks/18-ts-5753.md) | TS-5753 | Tarefa | dev-ae95329f82 | a fazer |
| 19 | [Desligar a baixa de cancelamentos incompletos da VM](tasks/19-ts-5754.md) | TS-5754 | Tarefa | dev-ae95329f82 | a fazer |
| 20 | [Desligar a baixa de parcelas zeradas da VM](tasks/20-ts-5755.md) | TS-5755 | Tarefa | dev-ae95329f82 | a fazer |
| 21 | [Rota de consulta de contratos no platform-cessao](tasks/21-ts-5729-cessao-report-queries.md) | TS-5729 | Nova função | dev-a0893bc9a2 | em andamento |
| 22 | [Rota de consulta de liquidação no platform-cessao](tasks/22-ts-5730-cessao-report-queries.md) | TS-5730 | Nova função | dev-a0893bc9a2 | em andamento |
| 23 | [Validar as rotas do platform-cessao contra o SQL dos scripts](tasks/23-ts-5731-cessao-report-queries.md) | TS-5731 | Tarefa | dev-a0893bc9a2 | a fazer |
| 24 | [Posição de ativos no data-lake-api: lista opcional e VLTS I](tasks/24-ts-5742-lake-stock-position.md) | TS-5742 | Melhoria | dev-a0893bc9a2 | em andamento |
| 25 | [Posição de ativos e consulta do OCR no data-lake-api: ramos Dayvale e FBRX3](tasks/25-ts-5743-lake-stock-position.md) | TS-5743 | Melhoria | dev-a0893bc9a2 | a fazer |
| 26 | [Validar as rotas do data-lake-api contra o SQL dos scripts](tasks/26-ts-5732-lake-stock-position.md) | TS-5732 | Tarefa | dev-a0893bc9a2 | a fazer |
| 27 | [Shared: conexão do tipo API para os microsserviços, a GalaPay e a CVM](tasks/27-ts-5707-shared-api-connection.md) | TS-5707 | Nova função | dev-a0893bc9a2 | em validação |
| 28 | [Shared: catálogo fixo de consultas e prévias de dados e SQL](tasks/28-ts-5708-shared-api-connection.md) | TS-5708 | Nova função | dev-a0893bc9a2 | em validação |
| 29 | [Calendário de dias úteis: rota no data-lake-api e uso no shared](tasks/29-ts-5709-shared-calendar-schedule-alerts.md) | TS-5709 | Nova função | dev-a0893bc9a2 | em validação |
| 30 | [Shared: Origem com consulta e Gerar Arquivo no motor de fluxos](tasks/30-ts-5710-shared-query-source-and-file.md) | TS-5710 | Nova função | dev-a0893bc9a2 | em validação |
| 31 | [Shared: execução da rota de dados e ajustes de linhas](tasks/31-ts-5711-shared-query-source-and-file.md) | TS-5711 | Nova função | dev-a0893bc9a2 | a fazer |
| 32 | [Shared: regras nomeadas em código no catálogo, também sobre arquivos de entrada](tasks/32-ts-5712-shared-query-source-and-file.md) | TS-5712 | Nova função | dev-a0893bc9a2 | a fazer |
| 33 | [Shared: agenda por dia útil e aviso de falha de execução](tasks/33-ts-5713-shared-calendar-schedule-alerts.md) | TS-5713 | Nova função | dev-a0893bc9a2 | a fazer |
| 34 | [Shared: conexão do tipo E-mail e cadastro de contatos](tasks/34-ts-5714-shared-email-destination.md) | TS-5714 | Nova função | dev-a0893bc9a2 | em andamento |
| 35 | [Shared: resolução de destinatários e envio pelo Graph com anexos](tasks/35-ts-5715-shared-email-destination.md) | TS-5715 | Nova função | dev-a0893bc9a2 | em validação |
| 36 | [Shared: destino e-mail no bloco, item da execução e teste de conexão](tasks/36-ts-5716-shared-email-destination.md) | TS-5716 | Nova função | dev-a0893bc9a2 | a fazer |
| 37 | [Front: conexões API e E-mail e aba Contatos](tasks/37-ts-5719-front-report-sending.md) | TS-5719 | Nova função | dev-a0893bc9a2 | a fazer |
| 38 | [Front: Origem com consulta, filtros e prévias](tasks/38-ts-5720-front-report-sending.md) | TS-5720 | Nova função | dev-a0893bc9a2 | a fazer |
| 39 | [Front: Gerar Arquivo, destino e-mail e agenda por dia útil no editor](tasks/39-ts-5721-front-report-sending.md) | TS-5721 | Nova função | dev-a0893bc9a2 | a fazer |
| 40 | [Cadastrar URLs, tokens e credenciais dos envios no Parameter Store](tasks/40-ts-5722-report-migration-waves.md) | TS-5722 | Tarefa | dev-a0893bc9a2 | em andamento |
| 41 | [Migrar as listas de destinatários dos envios da mv_mail_list para contatos](tasks/41-ts-5723-report-migration-waves.md) | TS-5723 | Tarefa | dev-a0893bc9a2 | em andamento |
| 42 | [Onda 1: migrar e desligar os envios do FIDC Fornecedores e o aviso do Jurídico](tasks/42-ts-5724-report-migration-waves.md) | TS-5724 | Tarefa | dev-a0893bc9a2 | a fazer |
| 43 | [Onda 2: migrar e desligar Relação de baixas (Vektor) e os envios de liquidação do Mercato Pago](tasks/43-ts-5725-report-migration-waves.md) | TS-5725 | Tarefa | dev-a0893bc9a2 | a fazer |
| 44 | [Onda 3: migrar e desligar Estoque (VLTS I), Base de operações e estoque (FBRX3) e report do OCR](tasks/44-ts-5740-report-migration-waves.md) | TS-5740 | Tarefa | dev-a0893bc9a2 | a fazer |
| 45 | [Onda 4: migrar e desligar os envios com regra em código e fontes externas](tasks/45-ts-5741-report-migration-waves.md) | TS-5741 | Tarefa | dev-a0893bc9a2 | a fazer |
| 46 | [Migrar e desligar Valor conciliado e Resultado do processamento (Mercato Pago)](tasks/46-ts-5727-report-migration-waves.md) | TS-5727 | Tarefa | dev-a0893bc9a2 | a fazer |
| 47 | [GMUDs dos deploys da migração de relatórios](tasks/47-ts-5728-report-migration-waves.md) | TS-5728 | Tarefa | dev-a0893bc9a2 | a fazer |
<!-- /ws:items -->

## Situação

04/11/2026: projeto criado com o contexto da saída do Rafael. Em 05/11 começa o inventário da
máquina, base para quebrar o trabalho em tarefas.

16/11/2026: inventário preenchido (tarefa 01). São 153 itens, cada um com destino proposto: 50
já têm cartão, 44 ainda não. Os achados urgentes da passagem são o alarme de falha na caixa
pessoal do Rafael e a rotação das credenciais. Nada fica na EC2 (T19), e os 25 scripts de envio
de relatórios migram nos cards que já existem, sem card novo (T20).

17/11/2026: os envios de e-mail vão para uma tela nova, Automações, montada com blocos e com abas
por natureza (T21). Consultar API e Disparar e-mail viram blocos separados (T22, substitui T12 e
T16), o disparo reaproveita o módulo de e-mail do shared com cópia e anexo (T26), e os fluxos de
e-mail ficam na mesma tabela do Envio de Relatórios (T25). Os blocos de arquivo viram "Buscar
arquivos" e "Gravar arquivos" (T27), e os destinatários, inclusive clientes, ficam no Entra ID
(T28). Nomes das tabelas na T91 e clientes como convidados no Entra ID na T88.

25/11/2026: o Consultar API passa a descobrir rotas e contratos pela descrição openapi/swagger
dos serviços habilitados em env var JSON, sem lista manual de rotas nem catálogo fixo no
shared (T55). Os parâmetros têm campos tipados e o usuário mapeia listas da resposta JSON
para colunas, com mapeamento salvo na versão da automação (T56 e T57). Um novo bloco Calcular
data/hora produz variáveis que aparecem para seleção nos blocos seguintes, inclusive nos
campos e no corpo de requisições (T58 e T59). As mudanças de código ainda precisam ser feitas;
política de operações, casos especiais de listas, paginação, detalhes das variáveis e prévia
SQL permanecem nas D14 a D18. O registro não altera cards nem status no Jira.

26/11/2026: endpoint e corpo da requisição passam a ser digitados livremente no Consultar API,
sem descoberta de rotas ou geração de campos pelo openapi (T60, substitui esses pontos das
T55 e T56). As variáveis dos blocos anteriores ficam disponíveis para seleção e inserção no
campo em edição, inclusive no corpo, em uma estrutura que o shared resolverá na execução
(T61). Permanecem o mapeamento salvo (T57) e o bloco Calcular data/hora (T58). Sintaxe das
referências e composição exata da requisição ficam na D19. Somente documentação nesta sessão,
com handoff para retomada; nenhuma implementação ou escrita no Jira.

26/11/2026, respostas da D19: o usuário escolhe o serviço da env var, que traz a URL base, e
digita o caminho relativo; só GET (T62, fecha a D14). Parâmetros em chave e valor, como no
Postman, e cabeçalhos montados pela aplicação (T63). Referências `{{nome}}` com o nome do
bloco Calcular data/hora, número mantido como número no corpo e variável inexistente marcada
no editor (T64). Botão Adicionar data, que cria o bloco antes do bloco em edição, e data base
igual à data de execução do subfluxo (T65). Sem Ver SQL nem prévia; no lugar, Testar conexão
(T66, fecha a D18). Em aberto: corpo com GET, codificação, variável inexistente na execução
e Testar conexão (D19), paginação (D16), listas (D15), restante das datas (D17) e a D5.

26/11/2026, URL e parâmetros: o shared codifica a URL ao montar a chamada (T67). URL e lista
de chave e valor sincronizam nos dois sentidos, como no Postman, e aceitam variáveis do
Calcular data/hora ou a data base (T68). Em aberto na D19: se uma referência no caminho, como
`/relatorios/{{data}}`, aparece numa lista, sem virar parâmetro da query string.

26/11/2026, D5, D15, D16 e reprocessamento: POST só nas rotas de leitura listadas na env var,
com corpo JSON (T69). Uma linha por item da lista escolhida, lista interna só quando
escolhida (T70, fecha a D15). Paginação opcional por página ou deslocamento (T71, fecha a
D16). Autenticação como hoje (T72, fecha a D5). Reprocessar usa a data base da execução
original e Executar agora a atual (T73). A TS-5729 prevê cursor, prévia SQL e token de
serviço, que precisam ser revistos.

26/11/2026, D19: qualquer rota POST, com seletor GET ou POST e corpo só no POST (T74,
substitui a lista de rotas da T69). Variáveis do caminho numa segunda lista (T75). Variável
inexistente na execução falha o bloco (T76). Testar conexão com status e corpo da resposta,
escolha das colunas e prévia da tabela (T77). Caminho e parâmetros guardados separados
(T78). Em aberto na D19: limite e cursor da paginação. A variável vale só no subfluxo em
que é criada (T79), e as referências seguem a T80 ao renomear, remover ou mover blocos.

26/11/2026, rotas de origem: ficam só os dados que nenhuma rota devolve hoje (contratos por
data de cessão e vencimento, liquidação por pagamento, posição de ativos sem lista e com os
ramos novos, OCR) e as validações; saem namespace novo, cursor, prévia SQL, rota de opções e
token (T81). As rotas do platform-cessao paginam com `page` e `per_page` (T82). Lacunas
para migrar os scripts: agregado do write-off no lake, token e limite da GalaPay e o zip
CSV da CVM (D20).

26/11/2026, write-off: rota nova no módulo `mp_reports` do data-lake-api, irmã da
`GET /pdd-by-aging`, na TS-5741 (T83). A D20 fica com a GalaPay e a CVM.

26/11/2026, pendências fechadas: paginação (T84), Calcular data/hora (T85), confirmação do
teste com POST (T86), GalaPay e CVM (T87) e clientes como convidados no Entra ID (T88).

26/11/2026, como os scripts: as rotas novas não paginam e leem a réplica (T89, substitui a
T82). A ordem dos relatórios fica num bloco novo, Ordenar (T90).

26/11/2026, decisões do projeto: nomes das tabelas (T91), download desmarcado por padrão
(T92), a EC2 segue até o último item migrar (T93) e o Service Report lido em partes (T94).
Em aberto: D1 (nome do projeto) e D2 (destino de cada item).
