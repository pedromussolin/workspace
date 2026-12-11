Status: rascunho
Data: 04/11/2026
Tags:

# Continuar em outro chat

Leia antes: o `CLAUDE.md` da raiz, o `CLAUDE.md` desta pasta, a tabela de Tarefas do `README.md` e o `decisions.md`.

## Onde parei

### 11/12/2026 — scripts da VM classificados para a tela de Automações

Artefato privado, com nomes reais e sem e-mails, CNPJs, hosts nem buckets:
https://claude.ai/artifact/NxCsGeQJAXub1UnDHEn1ve. Fonte: o inventário da tarefa 01 (código de
09/11) e os blocos da `release/20261211-sdbx`.

- 76 scripts vivos: 5 já são automações (T100), 7 estão a uma peça, 32 precisam de várias peças
  e 32 não são da tela (escrevem na cessão, calculam e gravam em banco ou são ferramentas
  manuais). Os 26 apagados aparecem à parte.
- Por épico: TS-5704 com 36, TS-5705 com 14, chegada dos dados do MP (TS-5775) com 6 e 20 fora
  dos três (Tesouraria, Compliance e ferramentas do Bluedeck). Sem card, o script entra pela
  natureza do que faz.
- O número do épico da chegada dos dados não está no workspace; o artefato usa o card TS-5775.

### 11/12/2026 — migration das automações dos envios da VM (TS-5724, sem commit)

A T100 foi implementada na branch `feature/TS-5724-fluxos-dos-scripts-da-vm` do shared, criada a
partir da TS-5716 (`2def644`), sem upstream. Os dois arquivos estão sem commit: a migration
`7345f5f45509` (sobre a `6063a637cfde`) e o teste `test_automations_vm_report_flows.py`.

- Ficam 5 automações de e-mail, cada uma com a versão 1 e um agendamento `automations.run_flow`
  no horário da agenda do script (agendas 116, 121, 122, 124 e 134), tudo desligado. O Consultar
  API usa a conexão `API` com o prefixo `CFG_API_CESSAO_` ou `CFG_API_DATA_LAKE_`; sem ela,
  ficam as chaves `platform-cessao` e `data-lake-api`. A automação não é criada quando o nome, o
  dono ou o agendamento já existem. O downgrade só apaga as que continuam na versão 1, desligadas
  e sem execução.
- Ficam de fora, à espera de bloco ou rota: filtrar linhas, juntar fontes, valor calculado no
  corpo, outro e-mail quando não há linhas, mês por extenso, cópia no SharePoint, File 4, SFTP e
  as rotas que faltam (Mercato Pago final do dia, parcelas zeradas, upload de estoques).
- Conferido: no Postgres local, upgrade, downgrade, conflitos e busca da conexão. Na
  `release/20261211-sdbx`, com cópia descartável, a definição, a agenda e o período pedido à cessão.
  O teste passa 7 de 7 na sandbox. Na branch passam 3, e os 4 que precisam do Consultar API
  (TS-5708) ficam pulados.
- Para a sandbox, a release precisa de uma revisão de junção com a cabeça `084ae7f0d66e`.
- Antes de ativar, validar em paralelo: a antecipação conta dias entre as datas, e o script contava
  entre horários. Os corpos da diária, da mensal e da VLTS I saem sem data, porque o corpo não
  aceita variável. A VLTS I sai sem a coluna de índice, e sem estoque termina sem e-mail. Os
  horários vêm dos READMEs, sem conferir a `mv_schedule_reports`.

### 30/11/2026 — releases `release/20261130-sdbx` abertas para a sandbox

Montadas à mão a partir da `sandbox` atual (fetch e avanço da `sandbox` local; conferido às 16h
que todas contêm a `origin/sandbox`), PRs esperando revisão e merge do usuário:
platform-cessao #2814, apl-shared-service #93, apl-credit-whitelabel-api #290,
apl-credit-whitelabel #331 e data-lake-api #157. Os PRs de 27/11 seguem abertos, sem merge.
Os commits a mais nos PRs vêm da master (as branches de tarefa saem dela).

- data-lake-api: TS-5709, TS-5741 (`9cf0aa2`, write-off do Mercato Libero), TS-5742 (`37dd885`,
  lista opcional na posição de ativos e ramo do `credit_portfolio`) e TS-5743 (`de837af`,
  posição de dois administradores e `/ocr/report/ccb` e `/ocr/report/invoices` com `has_error`).
  Branches locais, sem upstream; só a release foi enviada. Conflito da TS-5743 com a TS-5709
  (routers `/calendar` e `/ocr`, tags) resolvido lado a lado. Suíte: 504 passam, a falha antiga
  de `test_shared_utils_boundaries`. Antes de subir: `SELECT` em sete tabelas novas para o
  usuário do serviço, listadas na descrição do PR.
- CI do front vermelho desde 27/11 em todas as branches, não pela tela: a imagem do runner
  (20261122) traz Google Chrome 158 e define `CHROME_BIN`, que o `validate.sh` respeita; o Chrome
  158 devolve `flow-start`/`flow-end` no `getComputedStyle`, e quatro testes de alinhamento
  esperam `flex-start`/`flex-end`. Localmente o Chromium do playwright-core 1.63.0 é o 153.

### 30/11/2026 — rotas da cessão implementadas (TS-5729 e TS-5730)

No módulo `relatorio` do platform-cessao, como o usuário pediu: `GET /relatorio/contratos`
(TS-5729, `e453880eb`, branch `feature/TS-5729-relatorio-contratos` da master `c6f88ce39`) e
`GET /relatorio/liquidacoes` (TS-5730, `ba608a3cd` e `215266980`, branch
`feature/TS-5730-relatorio-liquidacoes`, que sai da TS-5729). Sem paginação, na réplica, com
`statement_timeout` de 120 s; filtros e equivalência com os scripts em `docs/relatorio/`.
A suíte do platform-cessao não roda nesta máquina: depende de pacotes do índice privado
(`violeta`, `cnabo` e outros) e o modo automático barrou instalar do PyPI público com esses nomes
(risco de confusão de dependência). Verificação substituta em `~/.cache/cessao-harness`: SQL e
montagem compilados com SQLAlchemy 1.3.24 contra tabelas equivalentes, 27 testes passam; lint
limpo. Venv parcial em `~/venvs/platform-cessao` (Python 3.8.20, só ferramentas públicas).
A release foi refeita e publicada como `release/20261130-sdbx` (entrada acima).

### 27/11/2026 — release 20261127 na sandbox (PRs abertos)

PRs para a `sandbox`, abertos pelo `ws release publish --env sandbox`, esperando revisão e merge
do usuário: data-lake-api #155, apl-shared-service #92, apl-credit-whitelabel-api #288 e
apl-credit-whitelabel #329. Só as cópias `-sdbx` foram enviadas; as branches de código ficaram
locais. Pasta local: `~/.local/share/workspace/projects/vm-migration/release-20261127/`
(`release.toml`, `pr/` e os worktrees).

- shared: `release/20261127` com TS-5710, 5711, 5709, 5707, 5708, 5713, 5715, a
  `fix/TS-5584-anexo-xlsx-no-s3` e a TS-5716. A migration `a6f39013f6f1` foi reencadeada na
  cabeça da master (`5e7b2d94a1c8`, commit `35088fc` na TS-5710); a cópia tem a revisão de junção
  `75628e566180` (`8108195`), que não altera o banco. Teste de cabeça do Alembic da TS-5585
  generalizado na fix (`2ce5097`). Conflitos da TS-5715 e da fix resolvidos com a mesma
  resolução do `decfbcf`; os da TS-5716, com a versão da release mais as mudanças próprias dela.
- BFF: a TS-5718 recebeu a master (`40453bc`, conflito com as rotas da configuração de produto).
- Testes: shared 1123 unitários na release e 957 na cópia (a cópia sem o pacote `holidays`, da
  TS-5846, que não estava instalado); migrations e integração (11 + 5) num Postgres local
  descartável; BFF 1572 e 1569 em rotas e Automações (a suíte inteira não terminou em 15 min);
  front `validate.sh` ok, Karma 7216 e 7254; data-lake-api 24.
- Antes do deploy na sandbox: variáveis, roles, IAM do bucket, acesso da DBA (lista de schemas e
  tabelas já entregue), ordem data-lake-api → shared → BFF → front, workers antes da API.

### 27/11/2026 — arraste do editor commitado e cards em Code Review

- front: as seis edições de arraste de 25/11 viraram o commit `3c892109` na TS-5721 (arrastar
  pelo bloco inteiro, espera de 250 ms no toque, área de soltar até o fim da coluna, movimento
  único de 300 ms também na paleta, ajuda acima da sequência), como no protótipo aprovado (T53).
  TS-5720 (`582e705f`, `71547355`) e TS-5719 (`bc4cd0e0`, `d297eda5`) rebaseadas sobre ele, num
  worktree já removido. Karma completo verde: 6928 (TS-5721), 7001 (TS-5720) e 6951 (TS-5719).
  Os commits do front que não compilam sozinhos agora são `582e705f` (TS-5720) e `bc4cd0e0`
  (TS-5719). A `master` local do front foi atualizada para `fc3ad6d0` (release de 24/11).
- Jira: TS-5707, 5708, 5709, 5710, 5711, 5713, 5715, 5716, 5718, 5719, 5720 e 5721 em Code
  Review, passando por Em andamento (a data de início ficou 27/11; pelos commits, o trabalho
  começou em 23/11 e 24/11). As TS-5711, 5713, 5716, 5719, 5720 e 5721 seguem fora da sprint.
- Cards mortos pelas decisões: TS-5712 (T30) e TS-5714 (T28), ainda abertos. Com trechos mortos
  na descrição: TS-5711, 5716, 5719, 5720, 5727 e 5741.
- Simulação contra a `sandbox` local (de 23/11 a 25/11; o fetch falhou por SSH): conflitos entre
  as pilhas do shared (TS-5716 × TS-5708) e do front (TS-5720 × TS-5719); no `email_dispatch`, a
  TS-5715 e a TS-5716 colidem com as TS-5584 e TS-5585 do Pietro Nett (dois desenhos de anexo no
  mesmo campo `attachments`): o campo nasceu no commit `f27618f` (10/11), entrou na
  `release/20261124` em 18/11 e na master em 24/11 às 18:33 (`05f0db5`, PR #90 do shared); BFF em `src/delivery/api/__init__.py` com a TS-5624;
  a migration `a6f39013f6f1` parte de `c3f81d5a92e7` e a sandbox está em `0dc1ec9a10bf`, então
  a cópia `-sdbx` precisa de uma revisão de merge do Alembic. TS-5709 do data-lake-api entra limpa.
- Lacunas sem decisão: blocos Filtrar linhas e Juntar fontes (File 4, CVM, ganhos da VLTS I) e
  quem recebe o aviso de falha da TS-5713.

### 27/11/2026 — segunda rodada implementada (T57 a T92)

Com as decisões da tela fechadas, o usuário pediu a implementação. Um commit local novo por
card, sem push, sobre as branches de 24/11, que foram rebaseadas em pilha. Contrato desta
rodada no arquivo local `~/.local/share/workspace/projects/vm-migration/automations-contract-v2.md`.

- shared: TS-5710 Reprocessar com a data base original (`cccd7e7`); TS-5711 bloco Ordenar
  (`4529e34`); TS-5709 Calcular data/hora e variáveis do subfluxo (`67a38ef`); TS-5707 Consultar
  API com editor livre, mapeamento, serviços em `CFG_AUTOMATIONS_API_SERVICES`, token e nova
  tentativa, paginação e conexão HTTP (`08d6ce5`); TS-5708 Testar conexão, lista de serviços e
  POST confirmado (`91a04e4`). TS-5713 e TS-5716 só rebaseadas. 532 testes na ponta; as 7 falhas
  antigas continuam.
- BFF: TS-5718 `b831134` (rotas novas, `/queries` removida, POST confirmado exige criar ou
  alterar automações). 358 testes.
- front: TS-5721 `254ca88f`, TS-5720 `d6dfc8f1`, TS-5719 `dd99be11`; Karma completo verde em
  cada branch. As seis edições de arraste do editor, de 25/11, seguem sem commit no checkout
  da TS-5721 e passam sobre ela.
- Commits rebaseados que não compilam sozinhos (o seguinte corrige): shared `76afeec`
  (TS-5708 antigo), front `db25a231` (TS-5720 antigo) e `14800b5c` (TS-5719 antigo).
- GMUD revisada: variáveis novas e o risco das rotas POST. Fora desta rodada: rotas de origem
  (TS-5729, 5730, 5742, 5743) e o write-off da TS-5741, sem commit.

### 26/11/2026 — D3, D4 e D10 fechadas

T91 (nomes das tabelas), T92 (download desmarcado), T93 (EC2 segue até o último item) e T94
(Service Report em partes). Em aberto: D1 e D2. O responsável das TS-5729, 5730, 5742, 5741
e 5732 é o próprio usuário (`ws people me`); não há branch local delas no platform-cessao nem
no data-lake-api, então não há código a desfazer, só os cards a ajustar pelo `/card`. A
numeração tem T47, T48 e T49 repetidas, de antes desta sessão.

### 26/11/2026 — rota do write-off implementada (sem commit)

data-lake-api, branch `feature/TS-5741-write-off-mensal` (da master `1ca6e29`, sem upstream):
`GET /mp-reports/write-off` no `mp_reports` (T83), com SQL, modelos, repositório, business,
viewer e 12 testes novos com dublês; 30 testes do módulo passam, ruff e black limpos. Falta:
conferir na base real (o tipo de `con_nr_fundo_cnpj` e os números contra o script) e commit
quando o usuário pedir. `test_shared_utils_boundaries` já falha na master (`day_cache`).

### 26/11/2026 — sem paginação nas rotas novas

T89: as rotas novas não paginam e leem a réplica, como os scripts (substitui a T82). T90:
ordem dos relatórios num bloco novo, Ordenar, que não existe entre os blocos implementados;
valores vazios sempre por último.
Tarefas 04, 05, 21, 22 e 24 ajustadas; estimativas: 04 com 9,5 e 5 dias, 05 com 9 e 5.

### 26/11/2026 — Consultar API sem pendência de desenho

Aprovadas as sugestões: T84 (paginação, ordem por id, páginas grandes no lake), T85 (Calcular
data/hora, `{{data_base}}`), T86 (confirmação no teste com POST), T87 (GalaPay e CVM) e T88
(clientes como convidados no Entra ID). Fecham D11, D17, D19 e D20. Em aberto: D1 a D4 e D10,
que o usuário vai decidir agora; a ver se "paginar por id" quer dizer `after_id`.

### 26/11/2026 — rota do write-off

T83: rota nova do write-off no `mp_reports` do data-lake-api, na TS-5741 (duas datas e dias,
vários fundos, NPL fixo). Implementação pedida pelo usuário; a branch espera o fetch da master,
que falhou por `Permission denied (publickey)`. Nada criado no data-lake-api ainda.

### 26/11/2026 — rotas de origem e paginação

T81: rotas de origem só com os dados que faltam; saem namespace, cursor, prévia SQL, opções e
token. T82: `page` e `per_page` no platform-cessao. Tarefas 04, 05, 21, 22 e 24 atualizadas
no workspace; Jira não. Verificação dos 25 scripts: a paginação basta para o platform-cessao;
lacunas na D20 (agregado do write-off no lake, token e limite da GalaPay, zip CSV da CVM).
O usuário vai conversar com o dev das TS-5729, 5730 e 5742.

### 26/11/2026 — escopo das variáveis

T79: a variável vale só no subfluxo em que é criada. Sugestão para renomear, remover e mover
o bloco produtor registrada na D17, aguardando o usuário. A paginação (D19) foi explicada com
exemplo e segue aberta; a T75 (duas listas) já estava registrada. Sem commit.
T80: referências ao renomear, remover ou mover seguem a sugestão. D19 detalhada: nome de
parâmetro errado pagina sem fim, teto de tamanho para cedo; sugerida parada pela primeira
página e falha em página repetida.

### 26/11/2026 — D19 quase fechada

T74 a T78 registradas: qualquer rota POST, com seletor GET ou POST (substitui a lista de
rotas da T69); variáveis do caminho numa segunda lista; variável inexistente falha o bloco;
Testar conexão com status, corpo da resposta, escolha das colunas e prévia da tabela; caminho
e parâmetros guardados separados. Na D19 só resta a paginação (limite e cursor), que o
usuário vai pensar. Consequência registrada na T74: POST que grava dados fica ao alcance de
quem edita automações, e o Testar conexão grava de fato. Somente documentação, sem commit.

### 26/11/2026 — D5, D15, D16, POST e reprocessamento

T69 a T73 registradas: POST só nas rotas de leitura listadas na env var, com corpo JSON;
transformação das listas (fecha D15); paginação por página ou deslocamento (fecha D16);
autenticação como hoje (fecha D5); Reprocessar com a data base da execução original e
Executar agora com a atual. A TS-5729, em andamento com outro dev, prevê paginação por
cursor, prévia SQL e token de serviço: o cursor não é percorrido pela T71, e os outros dois
deixaram de ser necessários (T66, T72). Somente documentação, sem commit e sem Jira.

### 26/11/2026 — URL e parâmetros

T67 (o shared codifica a URL) e T68 (URL e lista de chave e valor sincronizadas nos dois
sentidos, como no Postman, com variáveis do Calcular data/hora ou a data base) registradas.
Pergunta aberta na D19: o usuário quer que `/relatorios/{{data}}` faça a referência aparecer
na lista, mas a linha viraria parâmetro da query string e duplicaria a data; sugerida uma
lista separada de variáveis do caminho. Somente documentação, sem commit.

### 26/11/2026 — respostas da D19

O usuário respondeu às perguntas da D19 e das D14 a D18; registradas como T62 a T66 em
`decisions.md`. Fecham D14 (só GET, serviços com URL base na env var) e D18 (Testar conexão
no lugar de Ver SQL e prévia). Caminho relativo ao serviço, parâmetros em chave e valor,
cabeçalhos pela aplicação, `{{nome}}` com o nome do bloco Calcular data/hora, botão
Adicionar data e data base igual à data de execução do subfluxo.

Ficaram abertos na D19: corpo da requisição com só GET (as rotas GET de hoje leem a query
string; a consulta de posição de ativos do data-lake-api é POST), codificação dos valores,
variável inexistente na execução e o que o Testar conexão mostra. D16 ganhou exemplo real: a
consulta de contratos do platform-cessao devolve 10 itens por padrão. D15, D17 (fuso,
reprocessamento, renomear variável) e D5 seguem abertas. Somente documentação, sem commit;
o workspace continua com `4e43760` e `d043291` locais, e o SSH falhou com
`Permission denied (publickey)`, provavelmente a chave fora do ssh-agent.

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

### 30/11/2026 — próximo passo de então (substituído em 11/12)

Conferido no código da `release/20261130-sdbx` em 30/11. O que falta de desenvolvimento:

1. Sem decisão, sem código:
   - Aviso de falha da execução (TS-5713). O card pede aviso por monitor ou e-mail; a agenda por
     dia útil está feita, o aviso não tem código no shared. Falta decidir quem recebe.
   - Blocos Filtrar linhas e Juntar fontes (File 4, CVM, ganhos da VLTS I). Nenhum dos 19 blocos
     faz isso, e esses relatórios não migram sem eles.
   - D1 e D2 (não bloqueiam a tela).
2. Front sem bloqueio, da lista de 25/11, não feito: aviso ao sair do editor com alterações não
   salvas (hoje só um texto no status), KPIs do dia, selo "Em paralelo com a VM", aba
   Agendamentos, pessoas por grupo no cartão do e-mail e "N linhas viram M".
3. Validação na base real (só leitura): TS-5731 (rotas do platform-cessao contra o SQL dos
   scripts), TS-5732 (rotas do data-lake-api) e, na TS-5741, o tipo de `con_nr_fundo_cnpj` e os
   números do write-off contra o script.
4. CI do front: esvaziar `CHROME_BIN` no passo de validação do `ci.yml` (entrada de 30/11).
5. Depois do deploy: as ondas de migração dos relatórios (TS-5722 a 5728, 5740, 5741) são
   configuração das automações na tela.
6. Jira pelo `/card`: TS-5712 e TS-5714 mortas, descrições com trechos mortos, T81, T83 e T89 nos
   cards TS-5729, 5730, 5741 e 5742.

Histórico do próximo passo:

1. **05/11:** começar a tarefa 01 (inventário da EC2), primeiro a data de saída do Rafael e a
   sessão de passagem com ele. O inventário serve também à tarefa 13 da Artemis V2.
2. Com o inventário, quebrar o trabalho em tarefas (`tasks/NN-*.md`) e fechar D1 e D2.

## Branches e worktrees

Locais, sem upstream (25/11): no apl-shared-service, `feature/TS-5710-motor-automacoes`,
`-5711-blocos-de-dados`, `-5709-calendario-dias-uteis`, `-5713-gatilho-dias-uteis`,
`-5716-disparar-email`, `-5707-consultar-api`, `-5708-catalogo-de-consultas`,
`-5715-email-unico-com-anexos`; no data-lake-api, `feature/TS-5709-calendario-dias-uteis`; no BFF,
`feature/TS-5718-automacoes`; no front, `feature/TS-5721-tela-automacoes`,
`-5720-paineis-dados-automacoes`, `-5719-conexoes-automacoes`.

## Próximo passo

1. Commitar, quando o Heitor pedir, a migration das automações (T100) e o teste na
   `feature/TS-5724-fluxos-dos-scripts-da-vm`; na release da sandbox, revisão de junção com a
   cabeça `084ae7f0d66e`.
2. Antes de ligar as 5 automações: remetente e destinatários na tela e uma semana em paralelo com
   os scripts (pontos de conferência na entrada de 11/12).
3. Os 7 scripts a uma peça (artefato de 11/12): MP12, MP17, MP18 e MP30 pedem rota nova; CL04,
   valor no corpo; CL20, filtrar linhas; CL26, renomear com regra.
4. Peças que mais destravam: rota nova (15 scripts), filtrar linhas (14), valor calculado no corpo
   (14) e juntar fontes (8).
5. Confirmar o número do épico da chegada dos dados do MP (card TS-5775).
6. Rever a lista de 30/11, movida para "Onde parei", contra a release de 11/12.
