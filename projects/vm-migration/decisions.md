Status: rascunho
Data: 04/11/2026
Tags:

# Decisões

Uma decisão por linha, com dono e data. Quando uma pendente fechar, ela vai para "Tomadas" com o motivo.

Desenho vigente do Consultar API: T60 a T78, registradas em 26/11/2026. O usuário escolhe
o serviço e digita a URL relativa a ele, com GET ou POST em qualquer rota, os parâmetros
sincronizados numa lista de chave e valor, como no Postman, valores codificados pelo shared
e referências `{{nome}}` às variáveis anteriores. O botão Testar conexão traz a resposta,
da qual o usuário escolhe as colunas, e a prévia da tabela. Substituem a descoberta via
openapi e os campos gerados das T55 e T56. Continuam o mapeamento salvo da T57 e o bloco
Calcular data/hora da T58; a T61 detalha a T59. Ver
[Consultar API vigente](#consultar-api-vigente). Rotas de origem reduzidas aos dados que
faltam (T81), sem paginação, como os scripts (T89). O write-off ganha rota própria
(T83). Paginação, datas, Testar conexão, GalaPay, CVM e clientes fecharam nas T84 a T88; o
Consultar API não tem pendência de desenho.
Somente documentação; nada implementado.

## Pendentes

Em "Quem", quem decide.

| # | Decisão | Quem | Data | Motivo |
|---|---|---|---|---|
| D1 | Nome definitivo do projeto (hoje provisório) | Pietro Nett | 04/11/2026 | o nome depende do que o inventário mostrar |
| D2 | Para onde vai cada item: repo existente, app novo, outra ferramenta ou desligar | Pietro Nett | 04/11/2026 | proposta por item na tarefa 01 (16/11/2026): 50 itens já com cartão, 44 sem cartão (4 envios fora dos 25 da TS-5717, jobs no shared, telas, projetos de Tesouraria e Compliance, ferramentas do Bluedeck), 23 para desligar e 29 que não migram |

## Tomadas

Em "Quem", quem decidiu.

| # | Decisão | Quem | Data | Motivo |
|---|---|---|---|---|
| T1 | Separar a saída do Rafael Frankl em dois projetos: liquidação do Mercato Libero na Artemis V2 e telas de operações aqui | Pietro Nett | 04/11/2026 | a liquidação já é o domínio da Artemis V2 (fechamento de lotes); as telas são outro público e outro ciclo |
| T2 | Tela Service Report (Middle, Mercato Pago): a migração para o portal se limita ao que a tela faz hoje na EC2 de automações. Os cinco arquivos (pool mix, ZIP do datatape, faixas DPD, PDD por faixa e vintage) são só para download; nenhuma integração de entrega (cessão, administrador ou cliente) | Heitor | 11/11/2026 | o time de operações confirmou que baixa os arquivos, monta à mão um report maior e o envia ao cliente; os destinos do §1 da spec de handoff estão errados, e nenhum deles aparece no código nem no Datadog [C] |
| T3 | Service Report: os campos "Faixas DPD — De/Até" (DPD = dias de atraso) saem da tela e entra um campo "Data da PDD", preenchido com a data do datatape (a fita da carteira que o cliente manda) e editável. O arquivo de faixas sai sempre, e a tela avisa quando a PDD vier vazia | Heitor | 11/11/2026 | as datas não mudam nenhum arquivo: só liberam o de faixas, e o "Até" vira a data da PDD [C]. O cálculo que as usava (saldo que passou de 30 dias de atraso no período) só existia no script antigo e não volta; se operações pedir, entra como acréscimo |
| T4 | Service Report no portal, em quatro repositórios: data-lake-api (PDD e a tabela da vintage no Redshift), apl-shared-service (navegação no S3, processamento e arquivos gerados), BFF e front. Módulo novo `mp-reports` (pasta `mp_reports`) no data-lake-api e no shared-service; branch `feature/TS-5625-service-report-mp`. Menu: Módulos › Middle › Relatórios MP | Heitor | 11/11/2026 | o data-lake-api já conecta no Redshift e faz DELETE e INSERT numa transação só; o shared-service já tem S3, Celery e agendador [C] |
| T5 | Estado do job em `scheduler.job_executions` (disparo MANUAL de um agendamento desativado) e progresso no Redis, com uma chave por execução, expiração e `updated_at` como sinal de vida | Heitor | 11/11/2026 | não cria tabela; a API e o worker são processos separados, então o estado não pode ficar em memória como na EC2 de automações [C] |
| T6 | Configuração por variável de ambiente no shared-service: CNPJ do fundo, credenciais, bucket e pasta do S3 do datatape, bucket de saída e retenção dos arquivos gerados, em minutos (limpeza por tarefa agendável, como a do disparo de e-mails) | Heitor | 11/11/2026 | padrão `CFG_{CONTEXTO}_{NOME}` dos repositórios; nada fixo no código |
| T7 | Grupo novo "Middle" no portal para as roles da tela | Heitor | 11/11/2026 | não existe grupo de Middle hoje; os grupos são Operações, Gestão, Risco, Produtos e outros [C] |
| T8 | Aceitas as recomendações de 11/11: o worker monta os `.xlsx`; gravação da vintage desligada por padrão; LOCK na tabela (ou lock no Postgres do data-lake-api, se faltar permissão); backend recusa `.filepart`, `TEST/` e arquivos de outro fundo; uma rodada por vez; aviso após 10 min sem progresso e falha após 45 min; porte fiel (três leituras do CSV); lista de rodadas de todos; rota e escopo `mp-reports` (`read` e `run`); download pelo BFF; página única; consulta de status a cada 3 s; rodar em paralelo com a tela antiga e comparar os arquivos antes de desligá-la | Heitor | 11/11/2026 | sem mudança sobre o que foi proposto |
| T9 | Rodada mais velha que a retenção dos arquivos (em minutos, `CFG_MP_REPORTS_RETENTION_MINUTES`; padrão 43200 = 30 dias) continua no histórico, sem os arquivos: o acompanhamento avisa que foram apagados, e o shared-service recusa o link de download. Quem apaga do S3 é a task `mp_reports.purge_outputs`, agendada pela migration para todo dia às 3h (Brasília); o agendamento nasce desativado e é ligado ambiente por ambiente | Heitor | 12/11/2026 | o histórico fica em `scheduler.job_executions` para sempre e os arquivos saem do S3 pela limpeza; sem isso, a tela oferecia "Baixar" e o S3 respondia erro. A retenção conta de quando os arquivos sobem: a tela usa o fim da rodada (logo depois do último upload) e a limpeza apaga a rodada inteira junta, contando do último arquivo que subiu, com 10 minutos de folga para nunca apagar o que a tela ainda oferece; conferir no S3 cada arquivo foi descartado por ser mais caro |
| T10 | No apl-shared-service, os Relatórios MP deixam de ser um módulo próprio e viram submódulo do `report_transfer`: cada camada vira um pacote (`business/`, `repository/`, `exceptions/`, `schemas/`, `viewer/`) com `mp_reports.py` e `receivables.py`, o envio de relatórios de recebíveis (aquisições, liquidações e estoque) que era o `report_transfer` inteiro. Nomes das tasks no Celery, `job_type` no agendador, rotas (`/report-transfer`, `/mp-reports`) e o schema `report_transfer` no Postgres não mudam | Heitor | 12/11/2026 | organizar o código sem migração de dados: o agendador guarda `report_transfer.*` e a fila guarda o nome das tasks; os jobs do MP seguem `mp_reports.*` para não aparecerem na tela de envio de relatórios, que lista pelo prefixo `report_transfer.` |
| T11 | Os arquivos gerados dos Relatórios MP ficam no bucket `apl-shared-service`, que já existe, na pasta `mp-reports` (sem bucket novo). O bucket é da mesma conta do serviço: só `CFG_MP_REPORTS_OUTPUT_BUCKET` e `CFG_MP_REPORTS_OUTPUT_PREFIX` são próprios, e a região e as chaves vêm da credencial padrão (`CFG_AWS_*`), que precisa de acesso ao prefixo. O datatape (`ftp-lenders-capitalis`) também é interno e usa a mesma credencial padrão, sem chave própria; o acesso vem da lista de buckets existentes do `resources.yaml` no argocd. Faltando uma variável obrigatória, as rotas respondem 503 e o log diz quais faltam (só os nomes) | Heitor | 12/11/2026 | mesma conta: uma credencial a mais seria só mais um segredo para guardar e rodar |
| T12 | **Substituída pela T22 em 17/11/2026.** Envio de relatórios (tarefa 02): a Origem da tela Envio de Relatórios aceita uma conexão do tipo API, ligada ao platform-cessao ou ao data-lake-api, com o token no Parameter Store. Não há bloco Consulta separado: o painel da Origem muda conforme o tipo da conexão | Heitor | 10/11/2026 | é o mesmo mecanismo do campo Bucket, que só aparece para S3 e GCS [C]; a paleta continua com uma origem só |
| T13 | **Substituída pela T55 em 25/11/2026.** O catálogo de consultas que a tela oferece fica fixo no shared-service | Heitor | 10/11/2026 | um lugar só para filtros, tipos de campo e opções; a tela monta o formulário a partir dele |
| T14 | A prévia SQL é gerada pelo microsserviço que executa a consulta e é só para leitura. A tela mostra também uma prévia dos dados. No Consultar API não há prévia SQL; no lugar, o botão Testar conexão (T66) | Heitor | 10/11/2026 | SQL montado fora do serviço poderia divergir do executado; a amostra de linhas confere mais do que o SQL para quem cuida do relatório |
| T15 | Bloco novo Gerar Arquivo, que transforma as linhas da consulta em xlsx ou csv antes do destino | Heitor | 10/11/2026 | depois dele o arquivo segue o caminho que já existe e pode ir também para SFTP ou S3 |
| T16 | **Substituída pela T22 em 17/11/2026.** E-mail é um tipo de conexão só de destino, com destinatários escolhidos de uma lista. Assunto, corpo, anexos e condições ficam no bloco de destino | Heitor | 10/11/2026 | a mesma lista recebe relatórios diferentes; os campos do destino mudam conforme o tipo da conexão |
| T17 | O platform-cessao ganha duas rotas de consulta: contratos e liquidação. Pagamento é uma granularidade da liquidação, não uma rota | Heitor | 10/11/2026 | uma linha recebida que traz o número da parcela gera um pagamento só [C]; a rota parte do processo e junta parcela, contrato e lote quando o relatório pede |
| T18 | Scripts apagados do repositório de automações não entram na migração | Heitor | 13/11/2026 | os commits de 05/11 e 09/11 apagaram nove scripts de e-mail, quatro deles do escopo de relatórios [C] |
| T19 | Nada fica na EC2 de automações: cada item do inventário (tarefa 01) migra ou é desligado. Ferramentas manuais também precisam de lugar e dono fora da máquina | Heitor | 16/11/2026 | a máquina vai ser desligada; manter itens nela deixaria tudo sem dono depois da saída do Rafael Frankl |
| T20 | Os 25 scripts de envio de relatórios migram nos cards que já existem no Jira, sem card novo: a TS-5707 é reaproveitada para a GalaPay e a CVM, a TS-5712 passa a aceitar arquivo de entrada e as ondas TS-5724, TS-5725, TS-5740 e TS-5741 recebem os 13 scripts que estavam fora da fase. Títulos e descrições de 22 cards atualizados no Jira, sem mudar prazos | Heitor | 16/11/2026 | evitar cards novos; a plataforma planejada já cobre quase tudo com consultas, regras nomeadas e o destino e-mail |
| T21 | Tela nova "Automações" no portal, para criar fluxos com blocos prontos, como no Power Automate, com abas por natureza (como a Conciliação de VALIDs e Estoques): envio de arquivos (SFTP, S3 e outros) e disparo de e-mails. Os envios de e-mail da EC2 de automações entram nela. A tela Envio de Relatórios continua até ser absorvida pela aba de envio de arquivos | Heitor | 17/11/2026 | um lugar só para tudo o que é automação montada por blocos, em vez de esticar a tela de envio de arquivos para e-mail |
| T22 | Consultar API e Disparar e-mail são blocos separados na paleta. Substitui a T12 (Origem que muda pelo tipo da conexão) e a T16 (e-mail como conexão de destino). Os blocos de arquivo (hoje Origem e Destino) ficam só para pasta e bucket, com nome novo na T27 | Heitor | 17/11/2026 | o fluxo fica legível como uma sequência de ações; "Origem" e "Destino" escondiam se o dado vinha de uma pasta ou de uma API |
| T23 | No apl-shared-service, módulo `automations` (`src/modules/automations/`) com os blocos por família (`blocks/schemas/` e `blocks/business/`, um arquivo por família, como `worksheets.py` e `control.py`), no plural como no `report_transfer`. Bloco não tem `repository` próprio: quem lê ou grava fora recebe o adaptador. O motor e os blocos de arquivo do Envio de Relatórios (`file_flow`) viram a família de arquivos, sem segundo motor, e as definições já salvas continuam válidas. A escrita de xlsx vai para `src/shared/utils`, para os Relatórios MP também usarem. Reaproveitar o máximo do que o shared já tem | Heitor | 17/11/2026 | módulo chamando módulo já é o padrão do repo (o `pre_trade` dispara e-mail pelo `email_dispatch`; o `report_transfer` usa o `scheduled_jobs`) [C]; um motor só evita duas regras de encadeamento |
| T24 | Os blocos rodam em linha reta. Cada execução tem um contexto com linhas, arquivos e variáveis; cada bloco declara o que recebe e o que entrega, e ao salvar o shared confere se a sequência fecha (generaliza a regra de ordem de hoje). Começa com a condição "parar se vier vazio"; ramos e repetições só quando um script pedir | Heitor | 17/11/2026 | hoje só passam arquivos entre os blocos [C], e os blocos novos produzem linhas (Consultar API) e arquivos (Gerar Arquivo); ramos e repetições custam muito e nenhum script do escopo pede |
| T25 | As automações de e-mail ficam na mesma tabela de fluxos do Envio de Relatórios (`report_transfer.flows`), com a aba como filtro. Nome da tabela e colunas mudam (D10) | Heitor | 17/11/2026 | quando a tela Envio de Relatórios sair, não sobra dado para migrar de uma tabela para outra |
| T26 | O bloco Disparar e-mail usa o `email_dispatch` do shared (template, remetente cadastrado, grupos do Entra ID, proteção contra envio repetido, desvio para a caixa de teste fora de produção) e manda um e-mail só, com Para, Cópia e Cópia oculta, e anexos. O `email_dispatch` ganha esse modo e o anexo | Heitor | 17/11/2026 | 38 dos 39 scripts que leem destinatários da `mv_mail_list` têm lista de cópia, e o aviso do Jurídico usa cópia oculta; o envio dos scripts é um e-mail só para todos [C]. Hoje o `email_dispatch` manda um e-mail por pessoa e não tem anexo [C] |
| T27 | Os blocos de arquivo passam a se chamar "Buscar arquivos" e "Gravar arquivos", com o subtítulo "SFTP, FTP, S3 ou GCS". O `type` no JSON dos fluxos (`source` e `destination`) muda junto com a D10, para não conviverem dois nomes | Heitor | 17/11/2026 | com Consultar API e Disparar e-mail na paleta (T22), "Origem" e "Destino" não diziam que se trata de pasta ou bucket |
| T28 | Os destinatários dos e-mails, internos e clientes, ficam no Entra ID. O bloco Disparar e-mail escolhe grupos ou endereços do diretório para Para, Cópia e Cópia oculta. Não há cadastro de contatos no shared, e a migração da `mv_mail_list` (TS-5723) vira criar grupos e contatos no Entra ID. Como o cliente entra no diretório é a D11 | Heitor | 17/11/2026 | um lugar só para as listas, mantido pela TI; o shared já resolve grupos do Entra ID [C]. Muda as TS-5714, TS-5719 e TS-5723, que previam um cadastro de contatos no shared |
| T29 | Calendário de dias úteis: rota nova de leitura no data-lake-api sobre a tabela de calendário do lake (fins de semana, feriados nacionais e ANBIMA). O shared consulta essa rota e guarda o resultado em cache por ano | Heitor | 17/11/2026 | é a mesma fonte que os scripts e o orquestrador da EC2 usam, então a comparação em paralelo bate; a lib `holidays` com o calendário da B3, que o data-lake-api usa por dentro, é outra fonte [C]. Falta conferir até que ano a tabela está preenchida e quem a mantém [H] |
| T30 | Os cálculos dos relatórios (fee, valor desembolsado, rótulos) são definidos pelo usuário na tela, num bloco de cálculo: ele escolhe as colunas que existem e escreve a conta. As colunas ficam numa lista selecionável ao lado da fórmula, e clicar insere a coluna onde está o cursor; digitar continua valendo. Nada de regra fixa em código. Detalhes na D12 | Heitor | 17/11/2026 | quem cuida do relatório ajusta a conta sem depender de deploy. Muda a TS-5711, que volta a ter a coluna calculada, e a TS-5712, cujas regras nomeadas em código deixam de existir; os scripts da onda 4 precisam ser conferidos contra o que a fórmula cobre [H] |
| T31 | Bloco de cálculo: nome "Calcular colunas". Entra também o bloco "Agrupar" (agrupa pelas colunas escolhidas e soma, conta, pega mínimo ou máximo) e o histórico de versões das definições dos fluxos (cada versão, quem e quando), que vai para a D10. Sintaxe da fórmula na D12 | Heitor | 17/11/2026 | o fee mensal do FIDC Fornecedores soma por contrato e parcela depois da conta [C], o que a fórmula linha a linha não faz; e uma fórmula de fee na tela muda o valor cobrado do cliente, então precisa de rastro de quem mudou |
| T32 | Fórmula do Calcular colunas como no Excel em português: `;` entre argumentos, vírgula decimal, coluna entre colchetes (`[Valor do título]`), clicada na lista ou digitada, e salva pela chave da coluna; operadores `+ - * / ^`, comparações, `E` e `OU`; funções `SE`, `ARRED`, `ABS`, `DIAS` e `DIAS_UTEIS` (pela T29). Avaliada por um interpretador próprio do shared, sem `eval`, com valores em decimal exato | Heitor | 17/11/2026 | o time de operações já escreve fórmulas no Excel; salvar pela chave evita que a conta quebre se o rótulo da coluna mudar |
| T33 | Ajustes da tela de Automações sobre a prévia de 17/11: a categoria da automação vira um dropdown, não abas; na paleta do editor, cada categoria de blocos tem cor própria (planilha em verde, como o Excel) e pode ser recolhida; os blocos são arrastados da paleta para a sequência e reordenados por arraste; a coluna da sequência e a dos detalhes do bloco têm o mesmo tamanho; os subfluxos aparecem na lista, no editor e na execução; o detalhe da execução não tem indicadores no topo; os destinatários do e-mail ficam escondidos atrás de um botão | Heitor | 18/11/2026 | o número de categorias vai crescer, e abas não comportam isso; cor e recolhimento ajudam a achar o bloco numa paleta que também vai crescer |
| T34 | As execuções continuam nas tabelas de hoje, generalizadas: `execution_steps` (nova) é o log de cada bloco executado, inclusive buscar e gravar arquivos; `execution_routes` tem uma linha por subfluxo de qualquer categoria, com as contagens zeradas quando o subfluxo não trata arquivo (um e-mail sem anexo fica com `found`, `selected`, `transferred` e `failed` em 0); `execution_files` só ganha linha quando há arquivo. Descarta a proposta de `executions` e `execution_items` de 18/11 | Heitor | 18/11/2026 | aproveita as tabelas e a tela que já existem, com uma tabela nova só para o log por bloco |
| T35 | `execution_routes` ganha a coluna `generated` para os arquivos gerados no subfluxo; `found` e `selected` continuam contando só o que veio da origem | Heitor | 18/11/2026 | cada coluna diz uma coisa só em qualquer subfluxo |
| T36 | O usuário monta qualquer fluxo: o subfluxo não precisa terminar em Gravar arquivos nem em Disparar e-mail. A validação só confere se cada bloco recebe o que precisa (T24). Muda a regra atual do motor, que exige exatamente um destino por subfluxo | Heitor | 18/11/2026 | liberdade para montar automações que hoje não estão previstas |
| T37 | `execution_steps` fica no schema `automations`; `execution_routes` e `execution_files` ficam num schema próprio de tratamento de arquivos (nome na D10) | Heitor | 18/11/2026 | o log por bloco é da automação; as contagens e as linhas de arquivo são do tratamento de arquivos, que outras telas também podem usar |
| T38 | O schema de arquivos se chama `file_transfer`, no estilo de `email_dispatch`. `connections` fica em `automations`, junto de `flows` | Heitor | 18/11/2026 | escolha do Heitor ao revisar a divisão por schema; o motivo não foi registrado |
| T39 | `route_summaries` só ganha linha quando o subfluxo envolve arquivo, isto é, tem pelo menos um bloco que lê, gera ou grava arquivo (Buscar, Ler planilha, Gerar planilha, Compactar, Gravar…). Subfluxo sem arquivo, como um e-mail sem anexo, não gera linha. Substitui o trecho da T34 sobre contagens zeradas. Um subfluxo com bloco de arquivo que não achou ou não gerou nada continua com linha, com as contagens em zero, porque é ela que explica a pasta vazia ou inexistente | Heitor | 18/11/2026 | não guardar linhas que não dizem nada sobre arquivos |
| T40 | Nomes no schema `file_transfer`: `route_summaries` (era `execution_routes`) e `file_results` (era `execution_files`) | Heitor | 18/11/2026 | sem o prefixo `execution_`, que o schema e o `task_id` já cobrem; considerados confirmados porque o Heitor usou `route_summaries` ao decidir a T39 |
| T41 | `route_summaries` vai para o schema `automations`, com uma linha para todo subfluxo da execução, envolva arquivo ou não. É de lá que a tela da execução lista os subfluxos, e não do log de blocos nem da definição em `flows`. Substitui a T39 e o trecho da T37 sobre `execution_routes`; `file_transfer` fica com `file_results` | Heitor | 18/11/2026 | listar os subfluxos sem usar o log de blocos (pedido do Heitor); com o nome gravado na execução, a lista também não depende de o fluxo ter mudado depois |
| T42 | A tabela de subfluxos da execução continua se chamando `execution_routes`, agora em `automations`, ao lado de `execution_steps`. Substitui o trecho da T40 que a renomeava para `route_summaries`; `file_results` continua | Heitor | 18/11/2026 | faz par com `execution_steps` no mesmo schema, e é a mesma tabela de hoje, só trocando de schema |
| T43 | Aprovados os ajustes da `execution_routes` (T41): contagens de arquivo e pastas em `NULL` quando o subfluxo não tem bloco de arquivo ou não rodou; colunas `status`, `started_at`, `finished_at` e `error`; linhas de todos os subfluxos criadas `PENDING` no começo da execução e atualizadas conforme rodam (`SKIPPED` se não escolhido, `REVOKED` se cancelado); `file_results` ganha `route_position`. O histórico fica sem status por subfluxo, sem reescrever dados | Heitor | 18/11/2026 | a linha de um subfluxo sem arquivo só faz sentido se disser como ele terminou; e a execução interrompida deixa de perder o resumo |
| T44 | Os subfluxos passam a se chamar `subflows` no banco e no código novo: `execution_routes` vira `execution_subflows`, `route_position` vira `subflow_position`, `route` vira `subflow`; a chave `routes` do JSON das definições vira `subflows` na mesma reescrita que troca o `type` dos blocos. As rotas antigas `/report-transfer` continuam respondendo com `routes` até a tela Envio de Relatórios sair. Substitui o nome da T42 | Heitor | 19/11/2026 | o mesmo nome que a tela usa ("Subfluxo") |
| T45 | `file_results` fica no schema `automations`, e o schema `file_transfer` deixa de existir; `email_dispatch` continua separado. Substitui a T37 e a T38 na parte do schema de arquivos | Heitor | 19/11/2026 | transferência de arquivo sempre acontece dentro de um fluxo (só a execução de fluxo grava essas linhas [C]); o disparo de e-mail é usado fora das automações, como no pré-trade |
| T46 | `execution_subflows` fica híbrida: colunas para o que todo subfluxo tem (`task_id`, `subflow_position`, `name`, `status`, `started_at`, `finished_at`, `error`) e `result` JSONB para o que depende do tipo (contagens de arquivo, pastas, linhas da API, e-mails). Os três níveis usam os mesmos nomes da `job_executions`: `payload` (entrada) e `result` (saída); em `execution_steps`, `payload` são os parâmetros já resolvidos e `result` o que o bloco produziu. Entrada e saída guardam parâmetros, contagens e referências, nunca os dados. A migration converte as contagens do histórico para o JSON. As somas de arquivos enviados e com falha por execução vêm de `file_results` pelo `status`, sem ler o JSON | Heitor | 19/11/2026 | sem colunas vazias para subfluxos sem arquivo; rastreabilidade de entrada e saída no fluxo, no subfluxo e no bloco |
| T47 | Baixar arquivo pela tela tem permissão própria, separada da permissão de ver a execução. Não há histórico de quem baixou: sem tabela de downloads | Heitor | 23/11/2026 | controlar quem pode tirar arquivos do sistema sem manter um registro de cada download |
| T48 | Por enquanto, só arquivos gerados no fluxo (`origin = GENERATED`, guardados na área da execução no bucket do shared) podem ser baixados pela tela, enquanto durar a retenção. Arquivos que só passaram da origem para o destino não têm download. `file_results` não ganha colunas de conexão. Se um dia o download for ampliado, a conexão e o bucket saem do `payload` dos blocos Buscar arquivos e Gravar arquivos em `execution_steps` | Heitor | 23/11/2026 | começar pelo caso que já tem o arquivo guardado no shared |
| T49 | O bloco Gerar planilha ganha a caixa "Disponibilizar download". Marcada, o arquivo gerado aparece com Baixar no detalhe da execução (para quem tem a permissão da T47). Desmarcada, o download fica oculto e o shared recusa o link. Proposta junto, confirmada na T92: caixa desmarcada por padrão; `file_results` ganha `downloadable`, gravado com o valor do bloco que gerou o arquivo, porque a linha pode apontar para o bloco que entregou (e-mail ou Gravar arquivos), e não para o que gerou; a mesma caixa no bloco Compactar | Heitor | 23/11/2026 | quem monta a automação decide se o arquivo pode sair do sistema pela tela |
| T47 | Os arquivos de uma execução ficam em três tabelas em `automations`: uma linha por arquivo (subfluxo, bloco que o produziu ou em que falhou, `origin`, `source`, nome, tamanho, status `OK` ou `FAILED`, erro) e duas tabelas de entrega ligadas a ela por chave estrangeira: entrega em pasta ou bucket (bloco, `destination`, status `SENT` ou `FAILED`, erro; inclui o Copiar original) e anexo em e-mail (bloco, `dispatch_key`; o resultado do envio fica no `email_dispatch`). Arquivo gravado e anexado tem uma linha de arquivo e uma em cada tabela de entrega; arquivo só gerado não tem entrega; arquivo que falhou antes da entrega fica `FAILED` sem entrega. Substitui `delivery`, `destination` e `dispatch_key` na mesma tabela (T40, T45) e a pergunta da `CHECK`. O histórico vira arquivo mais entrega em pasta na migration | Heitor | 23/11/2026 | cada arquivo aparece uma vez, cada entrega fica na tabela do seu contexto, sem colunas que dependem do destino |
| T48 | O `email_dispatch` não guarda nada sobre anexos, nem no `metadata` nem em tabela. A lista de anexos viaja só no pedido de envio, com as referências ao S3, e a task lê os arquivos de lá. O registro do que foi anexado fica nas tabelas de arquivo das automações, achado pelo `dispatch_key`. O `email_dispatch` só aceita anexos de um prefixo permitido do bucket (ex.: `automations/`) e recusa outro `bucket` ou `key`. A retenção das execuções das automações fica igual ou maior que a do `email_dispatch` | Heitor | 23/11/2026 | evita guardar a mesma informação em dois módulos; o envio não depende do registro, e a trava impede que um módulo mande por e-mail qualquer objeto do bucket. Se outro módulo passar a anexar arquivos, o registro desses e-mails entra no `metadata` |
| T49 | A T47 fica (depois de avaliada a volta para uma tabela só, por causa do peso de manutenção). Nomes: `automations.file_results` (uma linha por arquivo), `automations.file_storage_deliveries` (entrega em pasta ou bucket) e `automations.file_email_deliveries` (anexo em e-mail) | Heitor | 23/11/2026 | cada arquivo aparece uma vez, e cada entrega fica na tabela do seu contexto |
| T50 | Limpeza das execuções: uma task diária apaga, em lotes, as execuções com mais de N dias (`execution_subflows`, `execution_steps`, `file_results` e as entregas) e os arquivos gerados delas no S3. N vem de variável de ambiente (nome proposto `CFG_AUTOMATIONS_RETENTION_DAYS`), igual ou maior que `CFG_EMAIL_DISPATCH_RETENTION_DAYS` (T48). Não apaga `connections`, `flows`, `flow_versions` nem `scheduler.job_executions`. O agendamento nasce desligado em todos os ambientes | Heitor | 23/11/2026 | hoje nada apaga o histórico, e as planilhas geradas têm dados de cliente |
| T51 | Uma entrega só, sem a etapa de compatibilidade: worker e agendador (`beat`) parados durante a migration, depois religados. As views no schema antigo continuam, para a API que ainda estiver na versão anterior durante a troca, e a task `report_transfer.run_flow` continua registrada como apelido até a limpeza, para as mensagens que já estiverem na fila. A migration roda num Job do chart (`jobs: migration`); falta confirmar no chart se ele roda antes da troca dos pods | Heitor | 23/11/2026 | menos entregas; o worker e o agendador podem ficar parados alguns minutos numa janela sem agendamento |
| T52 | Todo fluxo começa pelo bloco "Adicionar gatilho", já colocado e que não pode ser removido nem movido. Nele o usuário escolhe o gatilho: manual ou automático (agenda e horário); outras opções, como escutar um bucket do S3, entram depois. O gatilho é do fluxo inteiro, acima dos subfluxos, porque a agenda é do fluxo; agenda e horário saem dos dados da automação e vão para o bloco. A fonte da agenda continua sendo `scheduler.scheduled_jobs`, e a execução continua registrando o tipo em `job_executions.trigger_type`; o gatilho não gera linha em `execution_steps` | Heitor | 23/11/2026 | obrigar a escolha do gatilho em todo fluxo e deixar espaço para gatilhos novos |
| T53 | A reordenação dos blocos por arrastar fica animada: os outros blocos abrem espaço e deslizam enquanto o bloco é arrastado, como o `Reorder` do Motion, sem áreas de "Solte aqui". No front em Angular, isso é o drag-and-drop do `@angular/cdk`, que já é dependência do whitelabel e já é usado no editor do Envio de Relatórios; o `Reorder` do Motion é só para React | Heitor | 23/11/2026 | reordenação mais limpa |
| T54 | Aceitas as escolhas feitas na implementação das Automações (24/11/2026, branches locais), antes sem decisão (era D13): (1) subfluxo com falha não para os seguintes, a execução falha no fim; (2) parceiro, produto e variante únicos por categoria; (3) a migration reordena os blocos antigos em filtros, descompactar e renomear, a ordem em que o motor antigo já aplicava; (4) automação migrada fica ativa se tem agendamento ativo, a versão 1 usa o agendamento de nome em primeiro lugar e o ativo liga e desliga todos os agendamentos dela; (5) fórmula com precedência do Excel (`-2^2` = 4), célula vazia como 0, `ARRED` com metade para cima, `DIAS_UTEIS` contando os dois dias, e erro numa linha falha o bloco; (6) sem calendário, agendamento por dia útil fica ativo e tenta de novo, e ativar um exige o calendário; (7) o template do Disparar e-mail recebe até 500 linhas, e quem está em mais de um campo recebe uma vez; (8) `scheduler.scheduled_jobs.job_type` não é reescrito: os agendamentos existentes e os da tela antiga continuam `report_transfer.run_flow`, os da tela nova usam `automations.run_flow` | Heitor | 24/11/2026 | nenhuma das oito estava nas decisões; a (8) evita que as abas Agendamentos e Execuções do Envio de Relatórios fiquem vazias |
| T55 | **Substituída pela T60 em 26/11/2026 quanto à descoberta de rotas e contratos.** O Consultar API passa a descobrir caminhos, métodos, parâmetros, corpo e modelos de resposta a partir da descrição openapi/swagger dos serviços. A env var JSON habilita somente os serviços; a proposta intermediária de também listar rotas na variável é substituída por esta descoberta. URLs base, localização da descrição e credenciais continuam na configuração do serviço, pelo Parameter Store. O shared normaliza os formatos de descrição e fornece os metadados ao front. Substitui a T13 e o catálogo fixo de filtros e colunas discutido nas TS-5707, TS-5708 e TS-5726; a política de execução das operações é a D14 | Heitor | 25/11/2026 | adicionar ou alterar uma rota documentada não deve exigir recadastrar seu contrato no shared; o contrato fica junto da implementação no serviço de origem |
| T56 | **Substituída pela T60 em 26/11/2026 quanto ao formulário gerado pelo contrato; resposta JSON mantida.** O usuário escolhe serviço e operação, preenche a requisição e obtém a resposta JSON para inspeção e mapeamento. A proposta inicial de edição JSON é refinada para um campo de texto por parâmetro, aceitando valores compatíveis com o tipo e as restrições declaradas. O corpo da requisição também aceita preenchimento e inserção de variáveis; sua estrutura vem da descrição da operação. O schema orienta e valida a entrada, em vez de um formulário fixo por consulta. Datas e horas calculadas em blocos anteriores podem preencher campos compatíveis (T58 e T59) | Heitor | 25/11/2026 | manter a flexibilidade de uma requisição HTTP com orientação de tipos; evitar depender de novos painéis específicos para cada filtro ou consulta |
| T57 | O usuário escolhe os dados da resposta JSON que quer transformar em colunas, a partir dos campos em formato de lista. O mapeamento fica salvo na versão da automação: caminhos, chaves, nomes e tipos das colunas. A descoberta ajuda a configurar; cada execução aplica o mapeamento salvo e entrega colunas estáveis aos blocos seguintes. A API de origem não precisa devolver os nomes de colunas fixados no catálogo antigo. Os casos especiais de listas e inferência ficam na D15 | Heitor | 25/11/2026 | permitir montar relatórios sobre respostas diferentes sem codificar cada projeção no shared, preservando o contrato consumido por cálculo, agrupamento e geração de arquivos |
| T58 | Criar o bloco Calcular data/hora, que produz uma variável reutilizável nos blocos seguintes. Regras relativas necessárias incluem primeiro e segundo dia útil deste mês, quinto dia útil de um mês atrás e sexto dia útil de três meses atrás. O cálculo passa a ser uma etapa explícita da automação, cuja saída é usada na requisição; a configuração deve preservar o comportamento relativo das execuções agendadas. Detalhes de interface, operações, data base e escopo ficam na D17 | Heitor | 25/11/2026 | calcular uma vez e reaproveitar a data ou hora nos consumidores, em vez de repetir regras dentro de cada campo do Consultar API |
| T59 | **Detalhada pela T61 em 26/11/2026; a compatibilidade de tipos no editor livre será tratada na D19, sem depender de openapi.** As variáveis produzidas por blocos anteriores aparecem numa lista selecionável nos blocos consumidores. Ao clicar, o usuário insere a referência no campo em edição, na posição do cursor; isso também vale para o corpo da requisição. O vínculo é resolvido na execução, preservando a data relativa, e não vira uma data fixa obtida durante a configuração. A lista deve considerar a compatibilidade de tipos do campo. A representação dos vínculos e o tratamento de mudanças na sequência estão na D17 | Heitor | 25/11/2026 | tornar as saídas anteriores reutilizáveis durante o preenchimento e manter a validação dos parâmetros e do corpo da requisição |
| T60 | Consultar API com endpoint digitado livremente em um campo de texto, inclusive com edição livre do corpo da requisição. Não buscar no openapi as rotas disponíveis nem o contrato para gerar o formulário; não exigir uma lista de rotas nem uma caixa tipada por parâmetro gerada pelo schema. Substitui esses pontos das T55 e T56. Permanecem a configuração dos serviços e credenciais no servidor/Parameter Store e a resposta JSON para o mapeamento salvo da T57. O alcance do endpoint e a composição da requisição são detalhados nas T62 a T64 e na D19 | Heitor | 26/11/2026 | o usuário quer escrever a chamada diretamente, sem depender da descoberta das operações e dos contratos documentados; pedido desta sessão é somente registrar, sem implementar |
| T61 | Exibir no Consultar API as variáveis criadas nos blocos anteriores. Clicar em uma delas insere automaticamente sua referência no campo de texto em edição, inclusive no endpoint e no corpo da requisição, seguindo a interação dos blocos de cálculo: operações disponíveis para seleção que preenchem a descrição do cálculo. A inserção usa uma estrutura reconhecida pelo shared, que resolve os valores na execução e monta a chamada aos serviços. Preservar a referência dinâmica em vez de salvar o valor de uma prévia. Detalha a T59; a sintaxe fica na T64 e o restante do contrato na D19 | Heitor | 26/11/2026 | reaproveitar as saídas dos blocos anteriores durante a edição livre, com a mesma interação já proposta para cálculos e uma representação que o shared consiga interpretar |
| T62 | **Ampliada pela T69 em 26/11/2026 quanto ao método.** No Consultar API, o usuário escolhe o serviço e digita o caminho relativo a ele; a URL base não aparece na tela. Os serviços disponíveis, com a URL base de cada um, ficam numa env var do Parameter Store. Só o método GET é permitido. Antes de chamar, o shared confere se o serviço está na env var, se o método é GET e se o caminho é relativo, sem esquema nem host. Fecha a D14 e o ponto de caminho relativo ou URL completa da D19 | Heitor | 26/11/2026 | o caminho livre não pode alterar nem excluir dados: no data-lake-api há rotas POST que gravam, como a da vintage e o cadastro de fundo da consolidação [C] |
| T63 | Parâmetros do Consultar API numa tabela de chave e valor digitados livremente, como no Postman; o shared monta a query string. Os cabeçalhos são montados pela aplicação e não são editados na tela; a autenticação continua na D5 | Heitor | 26/11/2026 | o usuário escreve a chamada como num cliente HTTP, sem ver nem digitar credenciais |
| T64 | Referência às variáveis no formato `{{nome}}`, guardada assim na versão da automação. O nome mostrado e inserido é o definido no bloco Calcular data/hora. No corpo, uma variável numérica continua número. Referência a uma variável que não existe nos blocos anteriores aparece no editor marcada como inexistente. Fecha os pontos de sintaxe, armazenamento, tipo e variável ausente na edição da D19 | Heitor | 26/11/2026 | marcador simples de digitar e de reconhecer no shared, que resolve o valor em cada execução |
| T65 | Na lista de variáveis do Consultar API, por enquanto só de data, um botão "Adicionar data" cria um bloco Calcular data/hora logo antes do bloco em edição. Uma das opções da lista é a data base, a data de execução do subfluxo vigente. A data base das datas calculadas é sempre essa. Fecha o ponto de data base da D17 | Heitor | 26/11/2026 | criar a data sem sair do bloco que vai usá-la, e ter a data da execução sem precisar de um bloco |
| T66 | **Detalhada pela T77 em 26/11/2026.** O Consultar API não tem os botões Ver SQL nem de prévia; a T14 deixa de valer para este bloco. No lugar, um botão "Testar conexão" chama o serviço com o caminho, os parâmetros e o corpo digitados pelo usuário. Fecha a D18 | Heitor | 26/11/2026 | uma chamada HTTP não tem SQL para mostrar; o teste confere a chamada antes de salvar |
| T67 | Os valores entram na URL codificados. O shared codifica a URL ao montar a chamada: o valor de uma variável no caminho vira um único trecho (a `/` de um valor vira `%2F`), e chave e valor de cada parâmetro são codificados na query string. A tela mostra o texto como foi digitado, com as referências `{{nome}}`. Fecha o ponto de codificação da D19 | Heitor | 26/11/2026 | um valor com `/`, `&` ou espaço mudaria o caminho ou os parâmetros se entrasse sem codificação |
| T68 | URL e lista de parâmetros sincronizadas nos dois sentidos, como no Postman. O usuário digita livremente a URL a partir do caminho relativo ao serviço (T62), com referências `{{nome}}` em qualquer ponto; o `?chave=valor` digitado na URL cria ou atualiza a linha na lista, e adicionar ou editar uma linha na lista vai preenchendo a URL. Na URL e nos campos da lista, o usuário insere uma variável criada num bloco Calcular data/hora ou a data base (T61, T64, T65). Detalha a T63 | Heitor | 26/11/2026 | o usuário edita onde for mais cômodo e vê a chamada inteira, com o comportamento conhecido do Postman |
| T69 | **Substituída pela T74 em 26/11/2026 quanto à lista de rotas POST.** Além do GET, o Consultar API aceita POST só nas rotas de leitura listadas na env var de cada serviço, como a consulta de posição de ativos de um fundo do data-lake-api, que recebe os contratos no corpo [C]. Nessas rotas, o usuário edita o corpo JSON, com referências `{{nome}}` (T64). O shared recusa POST em rota que não esteja na lista. Muda a T62 e fecha o ponto do corpo da D19 | Heitor | 26/11/2026 | há consultas que só existem como POST, porque levam listas que não cabem na URL; POST em qualquer rota permitiria gravar dados, como a vintage do data-lake-api [C] |
| T70 | Transformação do JSON em tabela (T57): uma linha por item da lista escolhida; uma lista interna só vira linhas se o usuário escolhê-la, repetindo os campos do item de fora; campo ausente fica vazio; um campo com tipos diferentes entre os itens faz o bloco falhar com uma mensagem que nomeia o campo; listas paralelas só se associam por posição mediante configuração. Fecha a D15 | Heitor | 26/11/2026 | evitar multiplicar linhas ou relacionar registros de listas sem correspondência; uma amostra não determina toda a estrutura possível da resposta |
| T71 | **Detalhada pela T84 em 26/11/2026.** Paginação opcional no Consultar API: o usuário informa o nome do parâmetro de página ou de deslocamento e o tamanho da página; o shared pede uma página atrás da outra, mantendo os demais parâmetros, até vir uma menor que o tamanho, com limite de páginas por execução. Fecha a D16 | Heitor | 26/11/2026 | rotas do platform-cessao devolvem 10 itens por padrão [C] (`cessao/api/cessao/viewers/cessao.py:116`); sem paginação, o relatório sairia incompleto sem erro |
| T72 | Autenticação do Consultar API mantida como hoje: o shared chama o platform-cessao com o token cru de hoje no `Authorization` e o data-lake-api sem token, e nenhum dos dois valida. Os cabeçalhos continuam montados pela aplicação (T63). Fecha a D5; a PC5 da tarefa 04 e o token de serviço da TS-5729 deixam de ser necessários | Heitor | 26/11/2026 | decisão do usuário. Consequência conhecida: com a URL livre (T60, T62, T74), as rotas GET e POST dos serviços habilitados, inclusive as que gravam, ficam ao alcance de quem edita automações |
| T73 | Dois botões de execução com datas base diferentes: Reprocessar usa a data base da execução original (ao reprocessar a de ontem, a data base é ontem); Executar agora usa a data base atual. Fecha o ponto de reprocessamento da D17 | Heitor | 26/11/2026 | o reprocessamento refaz o período da rodada original; a execução manual pede o período de hoje |
| T74 | Qualquer rota POST dos serviços habilitados pode ser chamada pelo Consultar API, sem lista de rotas na env var. A tela tem um seletor GET ou POST, e o editor de corpo aparece só no POST. O shared confere o serviço e se o caminho é relativo (T62). Substitui a lista de rotas da T69 e fecha o ponto de método da D19 | Heitor | 26/11/2026 | decisão do usuário, para não limitar as rotas. Consequência conhecida: rotas POST que gravam dados, como a vintage do data-lake-api e o cadastro de fundo da consolidação [C], ficam ao alcance de quem edita automações, sem autenticação nos serviços (T72), e o Testar conexão numa delas grava de fato |
| T75 | Referências no caminho, como `/relatorios/{{data}}`, aparecem numa segunda lista, "Variáveis do caminho", como as Path Variables do Postman: uma linha por referência, sincronizada com o caminho nos dois sentidos e fora da query string; trocar a variável na lista atualiza a URL. A lista de parâmetros fica com o que vem depois do `?` (T68). Fecha o ponto da referência no caminho da D19 | Heitor | 26/11/2026 | na lista de parâmetros, a referência do caminho viraria parâmetro da query string e a data iria duas vezes |
| T76 | Na execução, uma referência a variável inexistente faz o bloco falhar com o nome da variável, sem chamar o serviço. Fecha o ponto de variável inexistente da D19 | Heitor | 26/11/2026 | chamar o serviço com o marcador sem valor traria dados errados ou um erro difícil de entender |
| T77 | O Testar conexão mostra o status e o corpo da resposta, com as variáveis resolvidas na data do teste. Do corpo da resposta, o usuário escolhe os campos que vão virar colunas para o próximo bloco (T57, T70), e aparece uma prévia da tabela com as colunas escolhidas. Detalha a T66 e fecha o ponto do Testar conexão da D19 | Heitor | 26/11/2026 | conferir a chamada e a tabela que segue para os próximos blocos antes de salvar |
| T78 | A versão da automação guarda o caminho e a lista de parâmetros separados; a URL mostrada na tela é montada a partir deles. Fecha o ponto de armazenamento da D19 | Heitor | 26/11/2026 | um `&` ou `=` digitado num valor não quebra a sincronização entre a URL e a lista |
| T79 | Uma variável vale só no subfluxo em que é criada: os blocos seguintes do mesmo subfluxo podem usá-la, e os outros subfluxos não a veem. A data base (T65) também é a do subfluxo vigente. Fecha o ponto de escopo da D17 | Heitor | 26/11/2026 | decisão do usuário; cada subfluxo calcula as próprias datas, sem depender de outro |
| T80 | Referências `{{nome}}` ao mudar a sequência: o nome da variável é único no subfluxo; renomear atualiza as referências do subfluxo; remover o bloco produtor mostra antes onde a variável é usada e pede confirmação; depois de remover ou mover, a referência que fica sem variável antes dela, ou em outro subfluxo, aparece marcada (T64), e a validação ao salvar (T24) recusa a versão até a correção. Fecha o ponto das referências da D17 | Heitor | 26/11/2026 | o erro aparece na edição, e não numa execução agendada (T76) |
| T81 | Rotas de origem dos relatórios: o editor livre (T60, T74) dispensa o que era só para o catálogo, e ficam os dados que nenhuma rota devolve hoje. Saem o namespace novo, o cursor e a prévia SQL (PC1, DL5), as opções dos filtros (PC4) e o token de serviço (PC5). Ficam, como rotas comuns de cada serviço: contratos por data de cessão e por vencimento da parcela (PC2), liquidação por processo ou pagamento (PC3), posição de ativos sem lista obrigatória e com os ramos VLTS I, Dayvale e FBRX3, a consulta do OCR (DL1 a DL4) e as validações contra o SQL dos scripts (PC6, DL6). Muda as tarefas 04, 05, 21, 22 e 24 e o desenho da especificação do catálogo (TS-5726) | Heitor | 26/11/2026 | a tela não depende de rota nova, mas o editor livre não cria dados: `GET /cessao/query` filtra pela data do processo e não pela de cessão, só o pagamento tem parcela, lote e tipo de liquidação, e a posição de ativos exige a lista de contratos e só tem o ramo de um administrador [C] |
| T82 | **Substituída pela T89 em 26/11/2026.** As rotas novas do platform-cessao paginam com `page` e `per_page`, como o restante do serviço. O Consultar API as percorre pelo modo página da T71; o modo cursor não é necessário. Fecha o ponto do cursor da D19 | Heitor | 26/11/2026 | mesma convenção das rotas existentes [C] (`cessao/api/cessao/viewers/cessao.py:116`), que o shared já percorre sem configuração nova |
| T83 | Rota nova do write-off mensal no data-lake-api, no módulo de relatórios do Mercato Pago (`mp_reports`), irmã da `GET /pdd-by-aging`, no card TS-5741. Recebe um ou mais `fund_cnpj`, a `metric_date`, a `write_off_date` e os `overdue_days`, e converte as datas no prazo do contrato: entram os contratos que estarão vencidos há `overdue_days` ou mais na `write_off_date`. Devolve uma linha por fundo com contratos distintos, parcelas e as somas do valor presente e do PDD. Excluem-se sempre o produto NPL, os contratos já baixados e as parcelas com nominal atual zerado, como no script. Fecha o ponto do write-off da D20 | Heitor | 26/11/2026 | a posição de ativos não serve: devolve uma linha por parcela, com dados de devedores, valor presente justo e nominal original, sem produto nem marca de contrato baixado, e trazer o estoque inteiro dos FIDCs para somar no shared custaria milhões de linhas [C]; com duas datas, a automação usa só o Calcular data/hora (dia útil anterior e fim do mês); com vários fundos, o resumo interno sai de uma chamada |
| T84 | **Ajustada pela T89 em 26/11/2026: as rotas novas não paginam.** Paginação do Consultar API (detalha a T71): o usuário informa só o nome do parâmetro de página ou de deslocamento, e o shared preenche o valor a cada chamada; o deslocamento avança pelo número de itens recebidos; o tamanho, se o usuário quiser, vai como parâmetro comum da lista (`per_page=500`); na lista, a linha do parâmetro de página fica controlada pela paginação. A leitura para quando vier uma página menor que a primeira ou vazia, falha se uma página repetir a anterior e tem limite de páginas por execução: ao atingi-lo, o bloco falha, sem entregar dados parciais. O Testar conexão busca só a primeira página. As rotas paginadas das T81 e T82 ordenam por id crescente, e as do data-lake-api aceitam páginas grandes. Fecha a D19 | Heitor | 26/11/2026 | um nome de parâmetro errado faria a rota devolver sempre a primeira página, porque o platform-cessao não recusa parâmetros desconhecidos [C]; um teto de tamanho pararia a leitura cedo; uma das rotas paginadas de hoje ordena só pela data de criação do lote [C], e empates repetem ou pulam linhas; no Redshift cada página repete a consulta inteira [C] |
| T85 | Bloco Calcular data/hora (detalha a T58): seletor guiado de regra, posição e mês, sem editor `fx`, no fuso de São Paulo, com o calendário do lake da T29 para os dias úteis. Operações: dia útil anterior; N-ésimo dia útil do mês, com deslocamento de meses; primeiro e último dia do mês; último dia útil do mês; somar ou subtrair dias corridos ou úteis. A data base entra nas referências como `{{data_base}}`, nome reservado que nenhuma variável do usuário pode usar. Fecha a D17 | Heitor | 26/11/2026 | cobre as datas dos scripts da VM, como o dia útil anterior e o fim do mês do write-off e o N-ésimo dia útil de meses atrás (T58), sem pedir fórmula a quem não programa |
| T86 | O Testar conexão com POST pede confirmação antes de chamar, avisando que a chamada pode gravar dados no serviço | Heitor | 26/11/2026 | qualquer rota POST pode ser chamada (T74), sem autenticação nos serviços (T72), e o teste numa rota que grava grava de fato |
| T87 | Fontes de fora no desenho novo, sem rota nova: (1) GalaPay com autenticação configurada por serviço, credenciais no Parameter Store, token pedido pelo shared antes da chamada e espera com nova tentativa quando vier o 403 do limite de requisições; a paginação por `startAt` e `limit` usa o modo deslocamento da T84; (2) CVM pelo Buscar arquivos com URL HTTP, além de pasta e bucket, seguido de descompactar e Ler planilha. Fecha a D20 | Heitor | 26/11/2026 | a GalaPay exige token próprio, até 100 itens por página e limita requisições por minuto [C] (`Padtek/App_Boletos_Pagos.py:29`); o cadastro da CVM é um zip com CSV, não JSON [C] |
| T88 | Os clientes que recebem os relatórios entram no Entra ID como convidados, cadastrados no ambiente da empresa. Fecha a D11 | Heitor, com a TI | 26/11/2026 | decisão do usuário; convidado funciona sem mudar código, porque o shared aceita usuários ao abrir um grupo e descarta contatos [C] (`src/infra/graph/__init__.py:325`); consequência conhecida: cada convidado ganha login no ambiente da empresa |
| T89 | As rotas novas de relatório (T81) não paginam: devolvem todas as linhas numa resposta só, como os scripts da VM, que leem o resultado inteiro do banco de uma vez [C] (`pd.read_sql_query` na réplica da cessão e `fetch_dataframe` no Redshift, em `mv_lib/consultas.py`). As do platform-cessao leem a réplica com `@consulta_replica`, como os scripts. A paginação do shared (T71, T84) continua para as rotas que já paginam e para a GalaPay. Substitui a T82 | Heitor | 26/11/2026 | decisão do usuário, para seguir o padrão dos scripts; os volumes dos relatórios cabem numa resposta, como cabem hoje nos scripts, e some o risco de linha repetida ou perdida entre páginas e de repetir a consulta no Redshift a cada página |
| T90 | A ordem das linhas dos relatórios fica num bloco novo, Ordenar, e não nas rotas: o usuário escolhe uma ou mais colunas, cada uma crescente ou decrescente, com os valores vazios sempre por último. O bloco ainda não existe no desenho nem entre os blocos implementados nas branches locais [C] | Heitor | 26/11/2026 | 14 dos 25 scripts ordenam o resultado no SQL, quase sempre pela posição da coluna (`order by 1, 5`), e 2 deles também no pandas; 11 não ordenam [C]; com a ordem no bloco, a mesma rota serve relatórios com ordens diferentes |
| T91 | Nomes das tabelas das Automações: o schema `report_transfer` vira `automations`, com `flows` (ganha `category`), `connections`, `flow_versions` (T31), `execution_steps` (T34), `execution_subflows` (era `execution_routes`, T44), `file_results` (era `execution_files`, T40, T45), `file_storage_deliveries` e `file_email_deliveries` (T47, T49); `email_dispatch` continua fora (T45). Os ajustes de colunas da proposta de 18/11 (T41, T43, T46) valem como estão. São os nomes da migration das branches locais do shared [C] (`src/infra/postgres/migrations/versions/a6f39013f6f1_automations.py`). Fecha a D10 | Heitor | 26/11/2026 | os nomes já estavam decididos nas T31 a T49 e implementados; faltava a confirmação do conjunto |
| T92 | Confirmada a proposta da T49 (a do botão Disponibilizar download): a caixa vem desmarcada por padrão; `file_results` ganha `downloadable`, gravado com o valor do bloco que gerou o arquivo; a mesma caixa entra no bloco Compactar | Heitor | 26/11/2026 | quem monta a automação decide liberar o download; a linha pode apontar para o bloco que entregou, e não para o que gerou |
| T93 | A EC2 de automações continua ligada, sob responsabilidade do time, até o último item migrar ou ser desligado (T19). Na saída do Rafael Frankl, os acessos pessoais dele saem e as 48 credenciais são trocadas (IN10, TS-5565). Antes da saída: o alarme de falha passa para uma lista do time (IN04), as chaves dos SFTPs vão para o cofre (IN11) e o estado em disco é copiado (IN12). Fecha a D3; a data de saída ainda não está registrada | Heitor | 26/11/2026 | quase nada migrou ainda; desligar a máquina na saída pararia os envios e as rotinas que ainda rodam nela |
| T94 | Processamento do Service Report no apl-shared-service definitivo como na proposta da D4: só o `openpyxl` como dependência nova e os CSVs lidos uma vez, em partes, somando só os agregados, sem pandas. Fecha a D4 | Heitor | 26/11/2026 | o CSV de consumo tem 2,6 GB e não cabe inteiro na memória do worker; a comparação com a tela antiga na fase em paralelo confere os números |
| T95 | O anexo xlsx do disparo de e-mails que entrou na master em 24/11 (TS-5584, campo `attachments` com os dados da planilha) passa a seguir o fluxo das Automações: o arquivo gerado é gravado no S3 e o envio usa a referência, pelo mesmo caminho da TS-5715. O ajuste no fluxo da master é feito pelo Heitor | Heitor | 27/11/2026 | os dois anexos colidiam no mesmo campo com formatos diferentes [C] (`src/modules/email_dispatch/schemas.py:211` na master, `f27618f`); guardar no S3 tira os limites da fila (5000 linhas, 160 KB de JSON) e deixa um caminho único de anexo; custo: dado de liquidação passa a ficar em repouso no S3, com retenção, e o fluxo usado pelo platform-cessao muda |
| T96 | Os serviços do Consultar API viram conexões do tipo `API` em `automations.connections`: o `settings_prefix` aponta para as variáveis do serviço no Parameter Store, lidas pela `ApiConnectionSettings` quando a conexão é usada. Saem `CFG_AUTOMATIONS_API_SERVICES`, `ApiServiceSettings` e `ApiServiceToken`; o campo `service` do bloco passa a ser a chave da conexão e `GET /automations/api-services` lista as conexões API ativas, com o mesmo formato (sem mudança de contrato no BFF e no front para o bloco). Implementado sem commit na TS-5708 (shared), TS-5718 (BFF) e TS-5719/TS-5720 (front) | Heitor | 01/12/2026 | reaproveita o cadastro das conexões (tela, ativar, uso por fluxos, Conferir) e tira o JSON único lido no import, que derrubava API e worker com um erro de digitação [C] (testado com `AutomationsSettings` em 01/12) |
| T97 | Nas conexões `API`, `can_read` permite GET e `can_write` permite POST; pelo menos um dos dois | Heitor | 01/12/2026 | reaproveita as colunas existentes e dá controle de POST por serviço, que o JSON não tinha |
| T98 | O prefixo das conexões `API` aceita qualquer `CFG_..._`, como as de arquivo, inclusive um que a shared já usa (`CFG_API_CESSAO_` reaproveita a URL e o token da cessão). Recusada a restrição a `CFG_AUTOMATIONS_API_*_` | Heitor | 01/12/2026 | decisão do usuário, ciente de que quem cria conexão na tela alcança qualquer prefixo com URL e token (por exemplo `CFG_API_WHITELABEL_`) e chama qualquer rota com GET ou POST |
| T99 | A autenticação das conexões `API` vem de `<prefixo>AUTH_TYPE`, obrigatória e sem padrão, com uma classe de Settings por tipo, herdando de `ApiConnectionSettings`: `NONE`, `TOKEN` (token fixo em `AUTH_HEADER`, com `AUTH_SCHEME`), `BASIC` (`USERNAME` e `PASSWORD` em toda chamada) e `TOKEN_REQUEST` (POST em `TOKEN_URL` absoluta ou relativa, credenciais por autenticação básica ou no corpo, corpo em JSON ou formulário, token e vencimento por JSON Pointer, renovação perto do vencimento ou num 401). `HEADERS` e `QUERY_PARAMS` fixos valem em todos. As chamadas HTTP ficam no `ServiceClient`, fora das Settings. Substitui `TOKEN_PATH`, `TOKEN_USERNAME`, `TOKEN_PASSWORD` e `TOKEN_SCHEME`; a cessão passa a precisar de `CFG_API_CESSAO_AUTH_TYPE=TOKEN` | Heitor | 01/12/2026 | cada tipo cobra só as próprias variáveis e o Conferir conexão lista só elas, com obrigatória certa; o tipo explícito evita uma conexão sem autenticação por esquecimento |
| T100 | Os envios da VM viram automações por uma migration do apl-shared-service, na TS-5724, e não montados um a um na tela. Fluxo e agendamento nascem desligados. Dos 29 envios que o inventário manda para Automações, entram só os que os blocos e as rotas de hoje reproduzem: cessões diárias, cessões mensais e vencimentos do FIDC Fornecedores, base de operações do FIDC FBRX3 e estoque diário do FIDC VLTS I. Os outros esperam bloco ou rota. Remetente, Para, Cópia e Cópia oculta ficam vazios e são preenchidos na tela antes de ativar | Heitor | 11/12/2026 | evitar a migração manual de cada script. As listas de e-mail não vão para arquivo versionado (TS-5723), e sem destinatário a automação não salva nem ativa |

## Consultar API vigente

Revisões de 26/11/2026: T60 e T61 (editor livre) e T62 a T78 (respostas às perguntas da D19, que
fecham as D5, D14, D15, D16 e D18 e a D19, menos a paginação). **Somente decisões; nenhuma
mudança no código da aplicação foi pedida ou feita.** Permanecem T57 (mapeamento salvo) e T58
(Calcular data/hora).

### Edição da requisição

- O usuário escolhe um dos serviços da env var do Parameter Store, que guarda também a URL
  base de cada um, e digita o caminho relativo a ele (T62). URL base e credenciais não
  aparecem na tela.
- Seletor GET ou POST; qualquer rota POST pode ser chamada (T74). Antes de chamar, o shared
  confere o serviço e se o caminho é relativo. O Testar conexão numa rota POST que grava
  dados grava de fato.
- Parâmetros numa lista de chave e valor sincronizada com a URL nos dois sentidos, como no
  Postman: `?chave=valor` digitado na URL vira linha da lista, e cada linha adicionada entra
  na URL (T68). Os cabeçalhos são montados pela aplicação (T63).
- O shared codifica a URL ao montar a chamada: o valor de uma variável no caminho vira um
  único trecho, e chave e valor de cada parâmetro são codificados; a tela mostra o texto como
  foi digitado (T67).
- Referências no caminho, como `/relatorios/{{data}}`, aparecem numa segunda lista,
  "Variáveis do caminho", sincronizada com o caminho e fora da query string (T75).
- A versão guarda o caminho e a lista de parâmetros separados; a URL da tela é montada a
  partir deles (T78).
- O bloco não consulta openapi para oferecer rotas nem gerar campos (T60).
- Corpo JSON só no POST, com referências `{{nome}}` (T69, T74).
- Autenticação como hoje (T72).
- A resposta continua JSON. O usuário escolhe as listas e salva caminhos, chaves, nomes e
  tipos das colunas na versão da automação (T57): uma linha por item da lista escolhida, lista
  interna só quando escolhida, campo ausente vazio, tipo divergente falha o bloco (T70).
- Paginação opcional por página ou deslocamento (T71, T84): o usuário informa só o nome do
  parâmetro; para em página menor que a primeira ou vazia, falha em página repetida ou no
  limite. Serve às rotas que já paginam e à GalaPay; as rotas novas não paginam, como os
  scripts (T89). A ordem do relatório fica no bloco Ordenar (T90).
- Sem Ver SQL; o botão Testar conexão chama o serviço com o que foi digitado e mostra o
  status e o corpo da resposta; o usuário escolhe as colunas e vê a prévia da tabela (T66,
  T77).

### Inserção e resolução de variáveis

O bloco lista as variáveis dos blocos anteriores do mesmo subfluxo (T79), por enquanto só de
data, e a data base, que é
a data de execução do subfluxo vigente (T65). Clicar numa delas insere `{{nome}}` no campo em
edição: URL, chave ou valor da lista de parâmetros ou corpo (T61, T64, T68). O nome é o definido
no bloco Calcular data/hora. A versão da automação guarda `{{nome}}`, e o shared resolve o valor
em cada execução; a referência não vira a data mostrada no teste. No corpo, número continua
número. Referência sem variável aparece marcada no editor (T64) e, na execução, faz o bloco
falhar sem chamar o serviço (T76).

O botão Adicionar data, na lista de variáveis, cria um bloco Calcular data/hora logo antes do
bloco em edição (T65).

Renomear, remover ou mover o bloco produtor segue a T80. O bloco Calcular data/hora segue a
T85, e a data base entra como `{{data_base}}`. GalaPay e CVM seguem a T87.

### Fluxo previsto e retomada

1. O usuário cria as datas pelo bloco Calcular data/hora ou pelo botão Adicionar data.
2. No Consultar API, escolhe o serviço, digita o caminho e os parâmetros e clica nas variáveis
   para inserir as referências.
3. Testar conexão: front → BFF → shared → resolução das referências e da URL base → chamada ao
   serviço → resposta JSON → escolha das colunas → prévia da
   tabela.
4. A versão salva guarda a requisição com referências e o mapeamento de saída. No agendamento,
   o motor do shared calcula as datas da rodada, resolve a requisição, chama o serviço e aplica
   o mapeamento salvo, entregando as colunas aos blocos seguintes.
5. Executar agora usa a data base atual; Reprocessar, a da execução original (T73).

A cadeia de substituições é T13 (catálogo fixo) → T55/T56 (descoberta e formulário via openapi)
→ T60 a T78 (editor livre). O novo desenho não depende de `/openapi.json` nem `/swagger.json`.
O contrato antigo de `GET /automations/queries` e as rotas de prévia do shared/BFF ainda
precisam ser reconciliados com o Testar conexão; nenhum caminho novo foi decidido.

Antes de implementar, reconciliar o
contrato local, a GMUD e as tarefas afetadas. O registro não altera código, branches dos
serviços, descrições ou status do Jira. O editor livre não cria dados nem filtros que os
serviços de origem ainda não ofereçam: ficam as rotas da T81.

## Detalhamento das T55 a T59

Registro histórico de 25/11/2026. **Os trechos de descoberta via openapi e formulário gerado
foram substituídos pelas T60 e T61 em 26/11.** A implementação local descrita até a T54 ainda
usa o catálogo fixo. Os exemplos de mapeamento, paginação e datas continuam como contexto;
as sugestões não fecham as D14 a D19. Para implementar, usar a seção vigente acima.

### Descoberta dos serviços

Exemplo da nova configuração, sem caminhos de rotas:

```json
{
  "services": [
    "platform-cessao",
    "data-lake-api"
  ]
}
```

O nome definitivo da variável será escolhido na implementação. O shared obtém a descrição dos
serviços habilitados, resolve as referências aos modelos e oferece ao front as operações e seus
contratos. A biblioteca do serviço gera essa descrição a partir das rotas e dos modelos
declarados; não é necessário criar um catálogo manual equivalente no shared.

- `paths` descreve caminhos e métodos; `parameters`, os parâmetros de caminho e de consulta.
- Na versão 3 do padrão, `requestBody` descreve o corpo e `components.schemas` reúne modelos.
  Na versão 2, o corpo é um parâmetro `body` e os modelos ficam em `definitions`.
- `responses` descreve as respostas documentadas. Campos JSON livres ou modelos incompletos
  ainda precisam de uma resposta de teste, exemplo ou definição manual para detalhar os dados.
- O schema informa tipos, restrições, obrigatoriedade, formatos, exemplos e enumerações. Um
  parâmetro inteiro que identifica produto não fornece, por isso só, os produtos cadastrados.
- A descoberta de uma operação não substitui a autenticação da D5 nem fecha a autorização da
  D14. Também não cria filtros ou dados que a API de origem não ofereça.

No código consultado em 25/11/2026 [C], o data-lake-api usa a versão 3 do padrão e condiciona o
documento `/openapi.json` à configuração `CFG_FASTAPI_EXPOSE_DOCS`
(`src/infra/fastapi/__init__.py`). O platform-cessao usa a versão 2, gerada pela biblioteca de
rotas, com o documento padrão `/swagger.json` (`cessao/api/__init__.py`). Confirmar a
disponibilidade e a completude dos documentos no ambiente faz parte da implementação.

Referências do padrão: [versão 3](https://spec.openapis.org/oas/v3.1.2.html) e
[versão 2](https://spec.openapis.org/oas/v2.0.html).

### Requisição, resposta e tabela

Sequência prevista: selecionar serviço e operação; preencher os campos tipados e o corpo;
testar a requisição; inspecionar o JSON; escolher a lista e os campos; conferir a tabela e
salvar o mapeamento na versão do fluxo. A forma final de apresentar objetos e listas do corpo
precisa ser detalhada junto dos campos simples.

Fluxo previsto entre as camadas:

- Descoberta: front → BFF → shared → descrição do serviço habilitado → metadados normalizados
  para o formulário.
- Prévia: usuário preenche os campos → front → BFF → shared resolve variáveis e credenciais →
  rota do serviço → resposta JSON → seleção da lista e das colunas → mapeamento salvo.
- Execução agendada: agendador → worker/motor do shared → blocos Calcular data/hora →
  Consultar API resolve as referências → rota do serviço → mapeamento da versão salva →
  blocos seguintes.

O contrato anterior de `GET /automations/queries` precisa ser revisto com a substituição do
catálogo fixo. Os caminhos e formatos definitivos das rotas de descoberta e prévia do shared
e do BFF não foram fechados nesta discussão.

A proposta discutida para a D15 escolhe uma lista como origem das linhas. Seus itens viram
registros e os campos selecionados de cada item viram colunas. Exemplo genérico de resposta:

```json
{
  "items": [
    {"codigo": "00123", "descricao": null},
    {"codigo": "00456", "descricao": "Exemplo"}
  ]
}
```

O usuário selecionaria `/items`, depois `/codigo` e `/descricao` de cada item. A chave da
coluna, seu nome e o tipo seriam salvos. Caminhos do padrão JSON Pointer foram sugeridos como
representação interna; essa sintaxe não é uma exigência de digitação para o usuário.

Casos discutidos para detalhar a D15:

- Lista vazia com mapeamento salvo: preservar as colunas e produzir zero linhas, permitindo
  que Parar se vazio encerre o subfluxo. Na primeira configuração, usar o schema da resposta,
  um exemplo fornecido pelo usuário ou definição manual das colunas.
- Inferência: considerar vários itens da amostra; um campo ausente ou nulo no primeiro item
  pode existir nos seguintes. Um código textual como `00123` continua texto. Se a amostra não
  determinar o tipo, pedir confirmação ou usar o tipo documentado.
- Lista na raiz do JSON: permitir selecioná-la. Lista de valores: sugerida uma coluna de valor.
- Lista interna a cada item: expansão explícita, com decisão de quais campos do registro pai
  serão repetidos. Listas paralelas: não associar registros por posição sem regra definida.
- A descoberta não deve redefinir automaticamente as colunas a cada rodada. Ainda é necessário
  definir o tratamento de campos desaparecidos e de valores incompatíveis com o tipo salvo.

### Paginação

O caso de cursor discutido usa um parâmetro de consulta `cursor`, um `limit` e o campo
`next_cursor` da resposta. A primeira chamada leva o cursor vazio; a seguinte reutiliza os
filtros e envia o cursor recebido. Quando o próximo cursor é nulo, a busca termina. A lista
escolhida para as linhas é coletada de cada página.

Outros serviços podem usar número de página ou deslocamento. Os campos podem estar nos
parâmetros ou no corpo. O formato definitivo da configuração, a condição de término e os
limites de páginas e de linhas são a D16; não são dedutíveis apenas pelo nome dos parâmetros.

### Datas relativas e variáveis

A evolução discutida começou por datas relativas dentro dos campos da requisição. A T58
concentra esse cálculo em um bloco anterior. Os quatro exemplos pedidos correspondem a:

| Regra | Posição do dia útil | Deslocamento de mês |
|---|---|---|
| Primeiro dia útil deste mês | 1 | 0 |
| Segundo dia útil deste mês | 2 | 0 |
| Quinto dia útil de um mês atrás | 5 | -1 |
| Sexto dia útil de três meses atrás | 6 | -3 |

Para a D17, foram sugeridos um seletor guiado de regra, posição e mês, ou um editor de
expressões `fx`. A função `DIA_UTIL_DO_MES(6; -3)` foi apenas um exemplo de sintaxe própria,
não uma função já implementada. As strings por extenso propostas inicialmente podem ser
avaliadas como atalhos; não há uma gramática aprovada.

Também foram sugeridos: usar a referência da automação como base; preservá-la ao reprocessar;
usar o calendário do lake da T29; mostrar o valor calculado para uma referência de teste;
validar os valores resolvidos antes da chamada; informar falha quando faltar calendário ou o
mês não tiver o dia útil solicitado. O fuso e a representação de datas, horas e datas com hora
precisam ser definidos, incluindo sua compatibilidade com o schema da operação.

Exemplo de sequência, sem fixar a sintaxe de armazenamento das referências:

1. Calcular data/hora produz `data_inicio`.
2. Outro Calcular data/hora produz `data_fim`.
3. Consultar API usa as duas variáveis nos campos correspondentes, inclusive dentro do corpo.
4. O mapeamento da resposta fornece as linhas para os blocos de cálculo e de arquivo.

A seleção deve inserir o vínculo com a variável. O valor exibido numa prévia não congela a
data nas futuras execuções. Para a D17, foram sugeridos identificadores estáveis, nomes de
exibição editáveis, escopo inicial por subfluxo, validação de referências após remoção ou
reordenação e bloqueio de referências a blocos posteriores. Esses detalhes não foram
aprovados individualmente.

### Impacto na implementação e nos planos anteriores

- Adaptar o cadastro de operações e a prévia do shared, o repasse no BFF e o editor do front.
  Reavaliar os escopos descritos nas TS-5707, TS-5708, TS-5710, TS-5718 e TS-5720/5721.
- Adicionar ao motor variáveis tipadas e suas dependências, em paralelo às linhas e arquivos
  da T24. O bloco de data/hora precisa poder preceder Consultar API e preservar os dados que
  já passam pelo subfluxo. Essas são consequências técnicas do novo produtor de variáveis.
- Adaptar validação, prévias, versões e dados fictícios ao novo formato, incluindo a leitura
  das definições já existentes. Não registrar dados reais de resposta como parte do mapeamento.
- Rever o contrato local e a GMUD antes de usá-los para implementar ou publicar o novo desenho.
  Eles descrevem a entrega anterior até a T54.
- A descoberta não cancela automaticamente as consultas de contratos, liquidação, estoque e
  OCR: confirmar o que as rotas existentes cobrem e o que ainda precisa ser oferecido pelos
  serviços. Os status sincronizados dos cards não foram alterados por este registro.
