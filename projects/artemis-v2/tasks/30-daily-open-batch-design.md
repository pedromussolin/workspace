# Lote do dia: o lote aberto ganha a data de chegada do pagamento

Status: desenho de 08/12/2026, a partir das decisões do Pietro na mesma noite (perguntas 24 e 25).
Revisto em 09/12 com as respostas do fim da noite de 08/12: cada dia tem o seu fechamento (pergunta
31), a marcação gera um lote por dia (pergunta 30 (b), seção 4.10) e a chave do arquivo de
renegociação não se divide por dia (4.2). Entra nesta sprint, com a D43 e a TS-5733 ("Tudo que estamos
fazendo aqui vai entrar nessa semana e nessa sprint"). Código citado contra a cessão `origin/master`
**0dea9145c** (07/12); o que foi conferido em 09/12 vale para **be154bb6a** e diz isso. [C] = conferido
no código, na réplica ou no Datadog; [H] = hipótese, com o caminho para validar; "[minha decisão]"
marca o que o Pietro não decidiu e pode trocar na revisão. Termos como na D43
([13-d43](13-d43-retry-and-reconciliation-design.md)): avulso, avulso apto, vigente, conferência dos
avulsos.

## 1. Intenção

Nas palavras do Pietro (08/12): "ao invés do default ser 7 dias pra trás, quero só daquele dia,
inclusive isso deveria servir para a listagem, pagamentos que entraram hoje deveriam entrar no lote de
hoje. pagamento entrou hoje....pesquisar lote aberto COM A DATA DE HOJE, se existir...insere pagamento
la se nao tiver cria um novo lote".

O que melhora:
- **A listagem por data lê os lotes daquele dia direto.** Sai a contagem de "avulsos fora do período"
  (`contar_avulsos_fora_da_janela`, `cessao/api/liquidacao/refact.py:1171`), que lê todo o conjunto sem
  lote e levou de 142 a 338 s em `GET /liquidacao/fake-batches` em 02/12 [C].
- **O lote aberto fica limitado a um dia de pagamentos:** a soma ao vivo do lote aberto da TS-5733 (23a)
  fica limitada ao volume de um dia.
- **O fechamento só procura os avulsos do dia de cada lote,** em vez de 7 dias.

## 2. A regra

1. **O dia do pagamento é o da chegada ao sistema** (`liquidacao_pagamento.data_criacao`), no horário de
   Brasília (Pietro, 08/12, pergunta 24 (a)).
2. **O pagamento entra no lote aberto da chave daquele dia;** se não houver, nasce um lote novo. Se o lote
   daquele dia já fechou, abre outro lote do mesmo dia, como a chave já faz hoje quando o lote dela saiu
   de `pendente` (`_apontar_vigente_para_lote_novo`, `refact.py:1883`).
3. **Um lote por dia em todos os gatilhos** (manual, agendado e automático por chave), **menos o
   `por_remessa`,** onde a remessa é o lote (Pietro, 07/12, pergunta 5 (a); 08/12, pergunta 25 (a)),
   **e a chave própria do arquivo de renegociação** (4.2).
4. **Cada dia tem o seu fechamento** (Pietro, 08/12, pergunta 31: "Não né, segue aquela mesma lógica,
   cada dia tem que ter seu fechamento"). Fechar a linha de um dia fecha só aquele dia; a rodada do
   agendado fecha cada dia aberto da chave num fechamento próprio. Corrige a leitura de 08/12 da 25 (a),
   "fechar a chave fecha todos os dias dela".
5. **Cada lote do dia leva os avulsos aptos do seu dia.** É o "só aquele dia" do padrão. A marcação da
   tela continua aceitando uma data de até 3 meses para trás (pergunta 16; D43, 5.2), e gera um lote
   por dia de chegada, com a opção de juntar tudo no lote da linha (pergunta 30 (b); 4.10).

## 3. Como funciona hoje [C]

- **Vigente:** uma linha por (produto, fundo, originador, origem), pela restrição
  `uq_produto_fundo_originador_origem_pagamento` (`cessao/database/models.py:7108-7115`). O vigente de
  remessa grava `origem_pagamento = 'proc:<proc_id>'`, e a mesma restrição já dá um por remessa. A linha é
  reaproveitada: quando o lote sai de `pendente` ou o vigente fecha, a próxima entrada aponta a mesma
  linha para um lote novo (`refact.py:1883-1923`).
- **Entrada:** `chaves_da_liquidacao_para_lote_aberto` (`refact.py:1701`) tira as chaves distintas dos
  pagamentos da liquidação; `travar_vigente_aberto` (`:1773`) trava o vigente com `FOR SHARE` (TS-6011) e
  exige lote `pendente`; `_vincular_pagamentos_ao_lote_aberto` (`:1857`) faz o UPDATE guardado por
  `liquidacao_lote_id IS NULL`; sem lote utilizável, cria o lote e aponta o vigente, com até
  `LOTE_ABERTO_MAX_VOLTAS = 2` voltas (`:131`, `:1925-1961`). O filtro da chave é
  `_filtro_da_chave_do_lote_aberto` (`:1757`).
- **Fechamento da linha:** `close_open_accumulating_batches` (`:2485`) fecha num UPDATE todos os vigentes
  abertos da linha (produto, originador, fundo e, fora do `por_chave_sem_origem`, a origem), sem olhar o
  lote, e devolve os lotes. `_close_fake_batch` (`:4074`) põe **todos** os avulsos aptos da linha, de
  qualquer data, no primeiro lote `pendente` desses, ou num lote novo.
- **Rodada do agendado:** `chaves_a_fechar_do_produto` (`:2905`) une os vigentes abertos
  (`_chaves_com_lote_aberto_query`, `:2882`) às chaves com avulso apto de qualquer data (`:2853`).
- **Listagem L2:** a linha é a chave, em texto (`_chave_do_lote_fake_por_agrupamento`, `:743`;
  `_chave_do_vigente_aberto`, `:799`), no formato que `FakeBatchKey.parse` (`:553`) lê da direita para a
  esquerda: `origem:<origem>:<produto>:<originador>:<fundo>`. A janela da tela
  (`_janela_da_listagem_de_lotes_fake`, `:701`) é a meia-noite **UTC**, sem o fuso, e o que vale é a data
  do **processo** da liquidação (`_recortes_da_janela_da_listagem_de_lotes_fake`, `:715`); o pagamento é só
  o pré-filtro.
- **Datas:** `LiquidacaoPagamento.data_criacao` usa `default=dt.datetime.now` (`models.py:6605`), o
  relógio do pod, sem fuso. Não há `TZ` no `Dockerfile` nem no argocd da cessão, e na réplica o pagamento
  mais recente estava 1h09 atrás do `now()` UTC do banco, às 22:09 UTC de 08/12: **a data é gravada em
  UTC** [C] (`scripts/sql/20261208_lotedodia_fuso_data_criacao.sql`, pasta privada; o Parameter Store
  não foi conferido [H]). A cessão já tem o fuso de Brasília (`FUSO_BRASILIA`,
  `cessao/utils/horario.py:9`) e a janela UTC de um dia de Brasília (`janela_utc_do_dia`,
  `cessao/api/liquidacao/resumo_diario_repository.py:46`).

## 4. O desenho

### 4.1 O dia

- `dia = (data_criacao - 3 h)::date`, o mesmo deslocamento fixo do resumo diário (o Brasil não tem
  horário de verão desde 2019).
- Nas consultas, o dia vira um intervalo na própria coluna, `[dia 03:00 UTC, dia+1 03:00 UTC)`, por
  `janela_utc_do_dia`: assim o índice de `data_criacao` e o parcial dos avulsos
  (`idx_liquidacao_pag_data_filtrada`, só em produção; a D43 o põe numa migration, D-R8) continuam
  servindo.
- **A listagem passa a usar a mesma data e o mesmo fuso** [minha decisão]: a data do pagamento, que é a
  do lote, e o dia de Brasília. Hoje ela recorta pela data do processo em meia-noite UTC, ou seja, o
  "dia" da tela vira às 21:00 de Brasília.

### 4.2 A chave do vigente com o dia

- **Coluna nova `dia date NULL`** em `liquidacao_lote_vigente`, nula nas chaves `proc:` (o
  `por_remessa` não muda), na chave do arquivo de renegociação (abaixo) e nas ~37 mil linhas de hoje.
- **A chave do arquivo de renegociação não se divide por dia** (09/12, a partir da resposta à D44 de
  08/12). Hoje cada arquivo CNAB 500 de renegociação já cai numa chave e num lote próprios: a origem do
  pagamento leva a data e a hora do arquivo (`Reneg-PagPmt-<data-hora>`,
  `cessao/parsers/cnab500/renegociacao.py:66`, be154bb6a) [C]. A administradora exige no lote todos os
  pagamentos do `proc_id` do arquivo, e um arquivo que cruzasse a meia-noite viraria dois lotes
  `errado` (relatório de negócio de 08/12, pasta privada,
  `agents/review-20261208/negocio-renegociacao-recompra-aditamento.md`, 4.2). Essa chave fica com `dia`
  nulo, como a `proc:`, e o fluxo não muda (D44, 09/12: renegociação, recompra e aditamento ficam
  como estão).
  - Como a entrada reconhece a chave: pelo prefixo `Reneg-PagPmt-` da origem [minha decisão: é o que
    já separa a chave hoje e não pede consulta]. A outra forma, `existe_renegociacao_por_proc_ids`
    (`cessao/database/models.py:4863`, be154bb6a), consulta o contrato pelo `proc_id` a cada entrada.
  - **O que sobra:** no `por_chave_sem_origem` (hoje só o 1043) a origem não entra na chave, e os
    pagamentos do arquivo já caem no lote comum da chave [C]; com o lote do dia, eles ganham o dia como
    os outros, e um arquivo que cruzasse a meia-noite se dividiria. A primeira trava do relatório
    (chave pelo `proc_id` em qualquer agrupamento) resolveria, mas a D44 (09/12) decidiu não mexer
    no fluxo: fica como risco registrado. Nenhuma das 22 remessas de arquivo de
    3 dias cruzou a meia-noite (seção 5).
- **Dois índices únicos parciais no lugar da restrição atual** (`models.py:7108-7115`):
  - a chave sem dia: `(produto_id, fundo_id, originador_id, origem_pagamento) WHERE dia IS NULL`, a regra
    de hoje para as linhas de hoje e as `proc:`;
  - a chave do dia: `(produto_id, fundo_id, originador_id, origem_pagamento, dia) WHERE dia IS NOT
    NULL`.
  - Por quê: uma restrição única comum com `dia` aceitaria duas linhas de `dia` nulo da mesma chave, e o
    `NULLS NOT DISTINCT` não existe no SQLAlchemy da cessão (`sqlalchemy>=1.3.0,<1.4`,
    `requirements.txt:9`); índice parcial ele já declara (`ix_liquidacao_lote_vigente_proc_id`).
  - O `INSERT ... ON CONFLICT DO NOTHING` de `_apontar_vigente_para_lote_novo` não nomeia restrição
    (`refact.py:1920`), então continua segurando a corrida com os dois índices.
  - Os nomes seguem o processo (a chave do lote aberto sem dia e a do dia); a DBA revisa.
- **Migration** numa tabela de ~37 mil linhas [C, réplica, 08/12]: `ADD COLUMN` sem valor padrão (só
  catálogo), criar os dois índices e apagar a restrição antiga. Tudo com `lock_timeout` curto e repetição:
  - a entrada trava o vigente com `FOR SHARE` o tempo todo, e apagar a restrição pede trava exclusiva da
    tabela; uma espera longa dessa trava pararia todas as entradas atrás dela;
  - o `lock_timeout` fica abaixo dos 2 s com que a entrada desiste, para a espera não virar recuo (a
    DBA decide o valor);
  - o recuo que escapar vai para a nova tentativa da D43 (5.1).
- **As linhas de hoje ficam com `dia` nulo e não são tocadas** (Pietro, 08/12, pergunta 22): os 27.399
  vigentes de lote vazio do 1109 e os 2.077 que apontam para lote `concluido`. O lote aberto de hoje com
  pagamento (`dia` nulo) é uma linha própria, sem data na chave (4.6): fecha pela tela, na sua linha, ou
  na rodada do agendado, num fechamento próprio (4.5); a rodada ignora lote vazio e lote fora de
  `pendente` (D43, 5.2.8).
- **Nenhum `UPDATE` preenche `dia` nas linhas antigas** [minha decisão]: um lote de antes da virada pode
  ter pagamentos de vários dias, e dar a ele um dia mentiria na listagem.

### 4.3 A entrada

- `ChaveDoLoteAberto` (`refact.py:402`) ganha `dia` (nulo no `por_remessa`).
- `chaves_da_liquidacao_para_lote_aberto` acrescenta o dia de Brasília de cada pagamento às colunas
  distintas (fora do `por_remessa` e da chave do arquivo de renegociação, 4.2). [H] Os pagamentos de
  uma liquidação são gravados juntos (`cessao/dataclass.py:153`), então na prática é um dia por liquidação; o código não depende disso.
- `_filtro_da_chave_do_lote_aberto` (`:1757`) passa a filtrar o dia (`dia = :dia`, ou `dia IS NULL`
  quando a chave não tem dia). Isso alcança todos os que o usam: a trava (`travar_vigente_aberto`), o
  apontamento (`_apontar_vigente_para_lote_novo`) e o UPDATE dos pagamentos.
- `_vincular_pagamentos_ao_lote_aberto` (`:1857`) acrescenta `data_criacao` dentro da janela UTC do dia
  da chave.
- **Corrida das duas primeiras entradas do dia na mesma chave:** é a mesma de hoje quando o vigente
  ainda não existe. As duas criam lote; o `INSERT ... ON CONFLICT DO NOTHING` deixa só uma linha; a outra
  desfaz o savepoint e volta à trava, que agora acha o vigente do dia (`:1925-1961`). Nada novo além do
  dia na restrição.
- **Lote do dia já fechado:** o `UPDATE` de `_apontar_vigente_para_lote_novo` reaponta a linha do mesmo
  dia para um lote novo, como hoje (regra 2.2). Ele nunca alcança a linha de outro dia, porque o filtro
  da chave tem o dia.
- **Nova tentativa da D43:** chama a mesma entrada, então usa o dia de chegada. O pagamento que recuou às
  23:59 e entra às 00:05 vai para o lote do dia anterior, ou para outro lote do dia anterior se aquele
  já fechou.

### 4.4 O interruptor e o deploy

- **Interruptor "lote do dia"**, desligado no deploy e ligado depois que todos os pods estão na versão
  nova [minha decisão]. Fica no mesmo lugar do `LIQUIDACAO_LOTE_ABERTO_DESLIGADO` (Parameter Store,
  conferido com `~/bashes/list-parameter-store`).
  - **Por quê:** no rolling deploy, o código antigo não filtra o dia. Numa chave com o vigente nulo e o
    do dia, a trava dele (`.one_or_none()`, `:1773-1802`) acharia duas linhas e levantaria
    `MultipleResultsFound`, e cada entrada viraria recuo.
  - **Desligado:** a chave vai com `dia` nulo, e tudo funciona como hoje.
  - **Ligado e depois desligado de novo:** as entradas voltam ao vigente nulo da chave, e os vigentes com
    dia que ficaram abertos continuam como linhas do seu dia e fecham cada um no seu fechamento (4.5).
- **Ordem:** migration, depois o código com o interruptor desligado, depois ligar.

### 4.5 O fechamento

- **Cada dia tem o seu fechamento** (regra 2.4, pergunta 31). O pedido de fechamento passa a ser da
  chave **e do dia**, que já vão juntos no texto da chave da linha (4.6). Isso dá, sem mecanismo novo:
  - a marca da linha no Redis e o resultado do fechamento por (chave, dia), porque os dois usam o texto
    da chave (`FAKE_BATCH_CLOSING_LOCK_KEY` e `FAKE_BATCH_CLOSING_RESULT_KEY`, `refact.py:94-95`,
    be154bb6a) [C]. Dois dias da mesma chave fecham em paralelo sem se esperar: travam vigentes
    diferentes e levam avulsos de dias diferentes;
  - a rota de situação do fechamento (`/fake-batches/close/status`, `viewer.py:1053`) acompanha até 200
    linhas de uma vez (`FAKE_BATCH_CLOSING_MAX_STATUS_KEYS`, `refact.py:114`) [C], o que cobre os ~90
    dias da marcação (4.10).
- **`close_open_accumulating_batches`** (`:2485`) hoje fecha num UPDATE todos os vigentes abertos da
  linha, sem olhar o lote nem o dia [C]. Passa a filtrar o dia pelo mesmo `_filtro_da_chave_do_lote_aberto`
  da entrada (`dia = :dia`, ou `dia IS NULL` na linha sem dia). A linha de `dia` nulo da virada fecha
  sozinha, como qualquer dia. O vigente que aponta para lote fora de `pendente` não volta para registro
  nem envio, como a D43 trata os 2.077 que apontam para lote concluído (5.2.8).
- **Os avulsos do dia** (regra 2.5), no lugar de "todos os avulsos no primeiro lote" (`:4074-4125`): o
  fechamento do dia D leva os avulsos aptos da linha com `data_criacao` em D (a janela UTC de 4.1) para o
  lote de D, ou para um lote novo de D se o dele não está `pendente`. O avulso de um dia sem lote aberto
  aparece na listagem como linha do seu dia (4.6) e fecha nela; fora da tela, a conferência de hora em
  hora da D43 (5.3.5) o leva ao lote do seu dia, e a rodada seguinte o fecha.
- **Com a marcação** (data de até 3 meses): 4.10.
- **Diálogo da tela:** mostra o dia que vai fechar (data, pagamentos e valor), pelo mesmo predicado do
  fechamento (D-R6). Se a chave tem outros dias abertos, avisa (4.7).
- **Pré-teste do pedido** (`tem_vigente_aberto`, `:1653`): "vigente aberto do dia ou avulso apto do
  dia".
- **Rodada do agendado:** hoje ela já pede um fechamento por chave (`request_fake_batch_closing`, em
  laço sobre `chaves_a_fechar_do_produto`, `refact.py:3301-3334`) e espera o resultado de cada um
  (`_esperar_fechamentos`) [C, be154bb6a]. Passa a fazer o mesmo por (chave, dia):
  - os pares são os vigentes abertos com lote `pendente` e com pagamento, cada um com o seu dia (D43,
    5.2.8), mais as chaves com avulso apto **do dia corrente** de Brasília, em vez de 7 dias;
  - cada par fecha num fechamento próprio, na sua transação e com o seu envio (pergunta 31). A falha
    de um dia não desfaz os outros; o dia que falhou fica para a próxima rodada, com um ERROR por par,
    como hoje por chave (`:3327`);
  - quem recebe pagamento antes e depois da meia-noite ganha um lote a mais por dia: o do dia anterior,
    aberto depois da última rodada, fecha na primeira rodada do dia seguinte, num fechamento próprio;
  - o orçamento de tempo da rodada (`ORCAMENTO_FECHAMENTO_POR_HORARIO_SEGUNDOS`) passa a contar pares.
    **[H]** quantos pares a mais por rodada: pela seção 5, até +38% de lotes no agendado.
- **Automático por chave (1472):** o gancho do fim da remessa (`chaves_de_lote_fake_da_remessa`,
  `:1435`) passa a devolver os pares (chave, dia) dos pagamentos da remessa, e pede um fechamento por
  par. A remessa que cruza a meia-noite de Brasília sai em dois lotes, cada um no seu fechamento. É raro
  [C]: em 3 dias até 08/12, nenhuma das 22 remessas de arquivo cruzou a meia-noite (pela data do
  processo), e a mais longa levou 8 min 20 s, no 1901 (6 remessas e 254.812 processos em 3 dias).
- **`por_remessa` (1505, 1637) e a chave do arquivo de renegociação:** nada muda (4.2).

### 4.6 A listagem L2 e a lista da linha

- **A linha é a chave e o dia.** O texto ganha o dia no fim:
  `origem:<origem>:<produto>:<originador>:<fundo>:<AAAA-MM-DD>`. `FakeBatchKey.parse` já lê da direita,
  porque a origem pode ter ":", e passa a reconhecer a data no último campo; sem a data, é a linha de
  `dia` nulo da virada. A `proc:` não muda. Assim BFF e front repassam a chave como hoje.
- **A janela da tela é uma lista de dias de Brasília,** e cada dia tem as suas linhas:
  - a perna dos lotes abertos lê o vigente pelo dia (`dia BETWEEN :inicio AND :fim`); a linha de `dia`
    nulo entra pelo dia de criação do lote;
  - a perna dos avulsos agrupa pelo dia de chegada, pelo índice dos avulsos.
- **Sai `contar_avulsos_fora_da_janela`** (`:1171`) e o aviso "fora do período": o avulso de outro dia é
  linha do seu dia, e aparece quando a janela o inclui.
- **Lista de pagamentos da linha (B-R1):** hoje é um OR entre "avulsos da chave na janela" e "pagamento
  do lote aberto" (`lote_id IN` subconsulta do vigente), e esse OR, com o lote aberto de dezenas de
  milhares de pagamentos, é a causa da B-R1 (`agents/review-20261126/consolidado.md`, pasta privada).
  Com o dia, a linha vira duas consultas indexadas, unidas por `UNION ALL`: os pagamentos dos lotes do
  dia, pelo índice do lote, e os avulsos do dia, pelo índice parcial.
  - O card de bug da B-R1 (D43, passo 0) sai antes, com a correção provisória.
  - Este desenho é a forma definitiva da lista.

### 4.7 Troca de configuração e avisos do front

- A troca de gatilho ou agrupamento (D43, 5.6; pergunta 17 (a)) conta os lotes abertos com pagamento
  **por dia**. "Fechar e trocar" pede um fechamento por (chave, dia), como a rodada (4.5), e só troca a
  configuração quando todos terminam bem; se algum falhar, a configuração não muda e a tela mostra os
  dias que falharam [minha decisão: trocar com um dia ainda aberto deixaria esse lote no agrupamento
  antigo].
- Aviso novo no diálogo da tela "Fechar lotes", quando a chave tem outros dias abertos [minha decisão]:
  "Esta chave tem mais N dias abertos (de DD/MM a DD/MM). Cada dia fecha na sua linha."
- O aviso "para agendado" da D43 ganha "um lote por dia e por chave".

### 4.8 Os totais da TS-5733 (23a)

O desenho 04 lê o lote aberto pelo índice do lote, por vigente. Com o lote do dia, cada lote aberto tem
no máximo um dia de pagamentos; o desenho dos totais não muda.

### 4.9 Crescimento da tabela de vigentes

- Hoje a linha é reaproveitada por chave. Com o dia, nasce uma linha por chave e dia com pagamento.
- **[C, teto]** Pela estimativa da seção 5, ~3.000 lotes do dia por mês fora do `por_remessa`, ou seja,
  até ~3.000 linhas novas por mês: ~100 chaves ativas por dia e ~36 mil por ano, numa tabela de ~37 mil
  linhas hoje. A tabela é pequena e não precisa de limpeza nesta sprint.
- **[H]** O número exato de chaves ativas por dia pede a chave completa (originador pelo contrato, fundo
  pela parcela), a cadeia que a soma evita. Para medir depois da virada:
  `select dia, count(*) from liquidacao_lote_vigente where dia is not null group by dia`.

### 4.10 A marcação: um lote por dia de chegada

Pietro, 08/12, pergunta 30 (b): a marcação de até 3 meses gera um lote por dia de chegada, com aviso em
tela e, se der, a opção de escolher. "Quero entender a fundo sobre como isso será feito, não quero meter
uma gambiarra." O fluxo não cria um fechamento novo: faz, dia a dia, o mesmo fechamento de uma linha do
dia (4.5).

**Como o fechamento de uma linha funciona hoje [C, be154bb6a]:** a rota pede
`request_fake_batch_closing` (`refact.py:2974`), que põe a marca da linha no Redis
(`acquire_fake_batch_closing`, `:2556`) e enfileira a tarefa `cessao/tasks/fake_batch_closing.py:22`.
A tarefa chama `run_fake_batch_closing` (`refact.py:3941`), que fecha, renova a marca enquanto trabalha
e grava o resultado da linha (`save_fake_batch_closing_result`, `:2628`). O front acompanha pela rota de
situação, que lê os resultados (`get_fake_batch_closing_statuses`, `:3502`).

1. **Prévia, na réplica.** Ao escolher a data, o front chama uma rota nova de leitura da cessão, com
   `@consulta_replica`. Para a chave da linha e o intervalo da data marcada até o dia da linha, ela
   devolve os dias com algo a fechar: data, pagamentos e valor, separando o lote aberto do dia (o
   vigente com aquele `dia`, somado pelo índice do lote, como a L2) dos avulsos aptos do dia (agrupados
   pelo dia de Brasília, pelo índice parcial dos avulsos). É o mesmo predicado do fechamento (D-R6).
   - **[C]** Tamanho: de setembro a dezembro há no máximo ~20,3 mil avulsos somando todos os produtos
     (D43, 5.2.3); uma chave tem menos. O teto de 3 meses dá até ~92 dias.
2. **Diálogo,** com a lista dos dias e a escolha:
   - **um lote por dia** (o padrão): "Serão N lotes, um por dia, de DD/MM a DD/MM. Cada um vai para a
     administradora ao fechar.";
   - **tudo no lote da linha:** um fechamento só, que leva ao lote da linha os avulsos desde a data
     marcada, com registro no log do lote dos dias que entraram. É a forma da D43 (5.2.3) antes do lote
     do dia.

   Sem confirmação, nada fecha.
3. **Pedido.** Uma rota de escrita recebe a chave da linha, a data marcada e a escolha; valida o teto de
   3 meses; recusa se a linha de algum dos dias já está fechando (a marca no Redis); enfileira o job na
   fila do fechamento; e responde na hora com o texto da chave de cada dia (`…:<AAAA-MM-DD>`), que o front
   usa para acompanhar.
4. **O job** faz um fechamento comum por dia, do mais antigo ao mais novo, chamando para cada dia a
   mesma `run_fake_batch_closing` da tarefa de uma linha, com a marca daquele dia:
   - cada dia fecha na sua transação, com a trava do seu vigente; o dia sem lote aberto ganha um lote
     novo daquele dia com os avulsos dele;
   - cada lote vai à esteira logo depois do seu commit (G2 da D43: enviar primeiro, conferir depois);
   - o resultado de cada dia fica no Redis como o de qualquer linha, então a rota de situação serve sem
     mudança;
   - a falha de um dia não desfaz os dias já fechados nem impede os seguintes: o dia fica `failed` com o
     motivo, e um ERROR por dia, com a chave e o motivo no `extra`;
   - o dia que chega sem nada a fechar (fechado por outro caminho entre a prévia e o job) termina sem
     lote, com o motivo "nada a fechar" que o pedido já usa (`FAKE_BATCH_NOTHING_TO_CLOSE_REASON`).
   - **Por que em sequência, num job só [minha decisão]:** pedir os ~90 dias de uma vez, como a rodada
     do agendado faz com as chaves, poria todos na fila à frente dos fechamentos de outras chaves. Em
     sequência, o job ocupa um worker da fila e deixa os outros livres.
   - **[H]** O tempo de cada dia passado: poucos segundos, porque lê só os avulsos daquele dia pelo índice
     parcial. Medir na sandbox com 90 dias.
5. **Progresso na tela:** o front consulta a rota de situação com as chaves dos dias (até 200 por
   chamada, 4.5) e mostra cada dia como na fila, fechando, enviado ou com falha.
6. **"Tentar de novo"** pede de novo só os dias com falha, pela rota de fechamento de uma linha.
   Repetir é seguro: o pagamento só entra em lote pelo UPDATE guardado por `liquidacao_lote_id IS NULL`
   (desenho 04, seção 5), então um dia que de fato fechou não tem mais o que levar.

## 5. Números [C]

Réplica, 08/12/2026, pasta privada `scripts/sql/`:

- **Lotes a mais por mês** (`20261208_lotedodia_lotes_a_mais_30d.sql`): conta os lotes criados nos
  últimos 30 dias e enviados, fora do `por_remessa`. Cada um viraria um lote por dia de Brasília entre a
  criação e o envio. É um teto, porque um dia sem pagamento não gera lote.

  | Gatilho | Lotes hoje | Lotes do dia (teto) | A mais |
  |---|---|---|---|
  | agendado (4, 80, 1406, 81, 15, 581) | 1.039 | 1.436 | até +397 (+38%) |
  | automático por chave (1472) | 202 | 306 | até +104 (+51%) |
  | manual (16 produtos, sem 1109 e 1373) | 1.009 | 1.282 | até +273 (+27%) |
  | **total** | **2.250** | **3.024** | **até +774 (+34%)** |

  - Os maiores intervalos: 80 com um lote de 21 dias; 713 com 8; 4 e 1571 com 7.
  - 1109 e 1373 (85 e 84 lotes) saíram da conta: em parte dos lotes deles a data de envio é anterior à
    de criação, por mais de um dia (soma negativa). Não é fuso, e a causa não foi investigada: achado
    para card da próxima sprint.
- **Remessas que cruzam a meia-noite** (`20261208_lotedodia_remessas_cruzam_meia_noite.sql`): 3 dias, 10
  produtos de arquivo (8 com remessa no período), pela data do processo. Nenhuma das 22 remessas cruzou;
  a mais longa levou 8 min 20 s (1901).
- **Fuso da `data_criacao`** (`20261208_lotedodia_fuso_data_criacao.sql`): UTC (seção 3).

## 6. Testes

Integração no Postgres, como `test_lote_aberto_integracao.py`, porque o CI da cessão não sobe Postgres
(T-R3):

1. Dois pagamentos da mesma chave, às 23:59 e às 00:01 de Brasília (02:59 e 03:01 UTC): dois vigentes,
   dois lotes.
2. Duas primeiras entradas concorrentes do dia na mesma chave: um vigente e um lote.
3. Lote do dia fechado e um pagamento do mesmo dia chega depois: a mesma linha do vigente aponta para um
   lote novo do mesmo dia; o vigente de outro dia não muda.
4. Chave com 3 dias abertos: fechar a linha de um dia fecha só aquele dia, e os outros dois continuam
   abertos; a rodada do agendado fecha os 3, cada um num fechamento próprio; com a falha forçada de um,
   os outros dois fecham e são enviados.
5. A virada: o vigente de `dia` nulo com pagamento fecha na sua linha (sem data) ou na rodada, sem tocar
   os vigentes com dia; o de lote vazio e o de lote `concluido` não mudam.
6. Interruptor desligado: a entrada usa o vigente de `dia` nulo, como hoje. Ligado: o do dia.
7. `FakeBatchKey.parse` com origem que tem ":" e com e sem a data no fim.
8. Listagem com a janela de um dia de Brasília: o pagamento das 22:00 de Brasília (01:00 UTC do dia
   seguinte) aparece no dia de Brasília.
9. `por_remessa`: nada muda (vigente `proc:` com `dia` nulo).
10. Arquivo de renegociação no `por_chave` com pagamentos às 23:59 e às 00:01 de Brasília: um vigente
    de `dia` nulo e um lote.
11. Marcação com 5 dias, um lote por dia: 5 lotes, cada um com os avulsos do seu dia, enviados na ordem
    dos dias; com a falha forçada do 3º, os outros 4 fecham, e "tentar de novo" só no 3º fecha ele sem
    tocar os outros.
12. Marcação com "tudo no lote da linha": um lote, com o log dos dias que entraram.
13. Clique na linha de um dia enquanto o job da marcação fecha aquele dia: recusado pela marca no Redis.
14. Migration: sobe e desce numa cópia com as linhas de hoje, com `lock_timeout`.

## 7. Perguntas respondidas

1. **Os avulsos que a marcação traz** (de dias anteriores, até 3 meses): um lote por dia de chegada, com
   aviso e a opção de juntar tudo no lote da linha (Pietro, 08/12, pergunta 30 (b); 4.10). A
   recomendação era o lote da linha; ficou como opção.
2. **Fechar a linha de um dia fecha os outros dias da chave?** Não: "cada dia tem que ter seu
   fechamento" (Pietro, 08/12, pergunta 31; 4.5).

## 8. Card e ordem

Card próprio, nesta sprint (Pietro, 08/12), depois do passo 4a da D43 (janela da rodada) e antes do
passo 4b (fechamento e tela com a janela). Assim a janela nasce já como "o dia", e a tela muda uma vez
só:

1. Migration do `dia`, com `lock_timeout` e a revisão da DBA.
2. Entrada e interruptor (4.3, 4.4), desligado.
3. Fechamento por dia (4.5), rodada e gancho do automático.
4. Listagem e lista da linha (4.6), sem mudança de contrato no BFF; front com o dia na linha e os avisos
   (4.7).
5. Marcação por dia (4.10): prévia, pedido e job na cessão; as duas rotas no BFF, com a permissão do
   fechamento; diálogo, progresso e "tentar de novo" no front.
6. Ligar o interruptor na sandbox, validar, depois em produção.

Repos: cessão (código e migration), BFF (as duas rotas da marcação), front (linha com o dia, diálogo,
progresso), argocd não muda (a variável do interruptor vai no Parameter Store). A estimativa de 2 a 3
dias com os testes (08/12) não tinha a marcação por dia (passo 5): refazer no plano da sprint **[H]**.

## Consultas desta análise

- Réplica, pasta privada `scripts/sql/`: `20261208_lotedodia_lotes_a_mais_30d.sql` (lotes por gatilho e
  produto em 30 dias; só a tabela de lotes, 0,1 s); `20261208_lotedodia_remessas_cruzam_meia_noite.sql`
  (3 dias de `liquidacao_processo` dos produtos de arquivo, 12,6 s);
  `20261208_lotedodia_fuso_data_criacao.sql` (o pagamento mais recente contra o `now()` do banco, 0,1 s).
- Código: `git -C ~/repos/platform-cessao show origin/master:<caminho>`, em `0dea9145c`; as citações
  marcadas com be154bb6a, em 09/12.
