# Lote do dia: o lote aberto ganha a data de chegada do pagamento

Status: desenho de 08/12/2026, a partir das decisões do Pietro na mesma noite (perguntas 24 e 25).
Entra nesta sprint, com a D43 e a TS-5733 ("Tudo que estamos fazendo aqui vai entrar nessa semana e
nessa sprint"). Código citado contra a cessão `origin/master` **0dea9145c** (07/12). [C] = conferido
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
   `por_remessa`,** onde a remessa é o lote (Pietro, 07/12, pergunta 5 (a); 08/12, pergunta 25 (a)).
4. **Fechar a chave fecha todos os dias abertos dela,** cada um no seu lote (pergunta 25 (a)).
5. **Cada lote do dia leva os avulsos aptos do seu dia.** É o "só aquele dia" do padrão. A marcação da
   tela continua aceitando uma data de até 3 meses para trás (pergunta 16; D43, 5.2).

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
  `por_remessa` não muda) e nas ~37 mil linhas de hoje.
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
  pagamento (`dia` nulo) fecha no próximo fechamento da chave, porque `close_open_accumulating_batches`
  não filtra o dia (4.5); a rodada do agendado ignora lote vazio e lote fora de `pendente` (D43, 5.2.8).
- **Nenhum `UPDATE` preenche `dia` nas linhas antigas** [minha decisão]: um lote de antes da virada pode
  ter pagamentos de vários dias, e dar a ele um dia mentiria na listagem.

### 4.3 A entrada

- `ChaveDoLoteAberto` (`refact.py:402`) ganha `dia` (nulo no `por_remessa`).
- `chaves_da_liquidacao_para_lote_aberto` acrescenta o dia de Brasília de cada pagamento às colunas
  distintas (fora do `por_remessa`). [H] Os pagamentos de uma liquidação são gravados juntos
  (`cessao/dataclass.py:153`), então na prática é um dia por liquidação; o código não depende disso.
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
    dia que ficaram abertos fecham no próximo fechamento da chave (4.5).
- **Ordem:** migration, depois o código com o interruptor desligado, depois ligar.

### 4.5 O fechamento

- **Fechar a linha fecha todos os dias dela** (regra 2.4). Já é o comportamento de
  `close_open_accumulating_batches` (`:2485`): o UPDATE não filtra o dia e fecha todos os vigentes
  abertos da linha [C], inclusive o de `dia` nulo da virada. O vigente que aponta para lote fora de
  `pendente` não volta para registro nem envio, como a D43 trata os 2.077 que apontam para lote concluído
  (5.2.8).
- **Os avulsos, por dia** (regra 2.5), no lugar de "todos os avulsos no primeiro lote" (`:4074-4125`):
  - para cada dia fechado, os avulsos aptos da linha com `data_criacao` naquele dia vão para o lote
    daquele dia, ou para um lote novo do dia se o dele não está `pendente`;
  - o avulso de um dia sem lote aberto não entra no fechamento pelo padrão. Ele chega ao lote do seu dia
    pela conferência de hora em hora da D43 (5.3.5), e o fechamento seguinte da chave o leva.
- **Com a marcação** (data de até 3 meses): o destino dos avulsos de dias anteriores é a pergunta 1 da
  seção 7.
- **Diálogo da tela:** mostra os dias que vão fechar (data, pagamentos e valor de cada um), pelo mesmo
  predicado do fechamento (D-R6).
- **Pré-teste do pedido** (`tem_vigente_aberto`, `:1653`): continua "vigente aberto ou avulso apto",
  com o avulso do dia da linha.
- **Rodada do agendado:** as chaves passam a ser os vigentes abertos com lote `pendente` e com pagamento
  (D43, 5.2.8) mais as chaves com avulso apto **do dia corrente** de Brasília, em vez de 7 dias.
  - Cada chave fecha todos os seus dias.
  - Quem recebe pagamento antes e depois da meia-noite ganha um lote a mais por dia: o do dia anterior,
    aberto depois da última rodada, fecha junto na primeira rodada do dia seguinte.
- **Automático por chave (1472):** o gancho do fim da remessa (`chaves_de_lote_fake_da_remessa`,
  `:1435`) continua pedindo a chave, e o pedido fecha todos os dias dela. A remessa que cruza a
  meia-noite de Brasília sai em dois lotes. É raro [C]: em 3 dias até 08/12, nenhuma das 22 remessas de
  arquivo cruzou a meia-noite (pela data do processo), e a mais longa levou 8 min 20 s, no 1901 (6
  remessas e 254.812 processos em 3 dias).
- **`por_remessa` (1505, 1637):** nada muda.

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
  **por dia**. "Fechar e trocar" fecha todos os dias.
- Aviso novo na tela "Fechar lotes", no diálogo: "Esta chave tem N dias abertos (de DD/MM a DD/MM).
  Fechar leva todos, um lote por dia."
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
4. Fechar a linha com 3 dias abertos: 3 lotes enviados, cada um com os avulsos do seu dia.
5. A virada: o vigente de `dia` nulo com pagamento fecha junto no primeiro fechamento da chave; o de lote
   vazio e o de lote `concluido` não mudam.
6. Interruptor desligado: a entrada usa o vigente de `dia` nulo, como hoje. Ligado: o do dia.
7. `FakeBatchKey.parse` com origem que tem ":" e com e sem a data no fim.
8. Listagem com a janela de um dia de Brasília: o pagamento das 22:00 de Brasília (01:00 UTC do dia
   seguinte) aparece no dia de Brasília.
9. `por_remessa`: nada muda (vigente `proc:` com `dia` nulo).
10. Migration: sobe e desce numa cópia com as linhas de hoje, com `lock_timeout`.

## 7. Perguntas que sobram

1. **Os avulsos que a marcação traz** (de dias anteriores, até 3 meses):
   - (a) vão no lote do dia da linha que o operador fechou, com registro no log do lote;
   - (b) um lote por dia de chegada (até ~90 lotes num clique).

   Recomendo (a): a marcação é uma exceção do operador, e o lote do dia continua sendo a regra para quem
   chega pela entrada.
2. **Confirmar: fechar a linha de um dia anterior fecha também o lote de hoje da mesma chave** (25 (a):
   "todos os dias abertos dela"). O lote de hoje se parte em dois: o que já tinha vai agora, e o resto do
   dia vai num lote novo de hoje.
   - (a) todos os dias, como decidido;
   - (b) só os dias até o da linha.

   Recomendo (a), que é o mesmo da rodada do agendado. O diálogo mostra a lista dos dias.

## 8. Card e ordem

Card próprio, nesta sprint (Pietro, 08/12), depois do passo 4a da D43 (janela da rodada) e antes do
passo 4b (fechamento e tela com a janela). Assim a janela nasce já como "o dia", e a tela muda uma vez
só:

1. Migration do `dia`, com `lock_timeout` e a revisão da DBA.
2. Entrada e interruptor (4.3, 4.4), desligado.
3. Fechamento por dia (4.5) e rodada.
4. Listagem e lista da linha (4.6), BFF sem mudança de contrato, front com o dia na linha e os avisos
   (4.7).
5. Ligar o interruptor na sandbox, validar, depois em produção.

Repos: cessão (código e migration), front (linha com o dia, diálogo), argocd não muda (a variável
do interruptor vai no Parameter Store). Estimativa de 2 a 3 dias com os testes (resposta de 08/12).

## Consultas desta análise

- Réplica, pasta privada `scripts/sql/`: `20261208_lotedodia_lotes_a_mais_30d.sql` (lotes por gatilho e
  produto em 30 dias; só a tabela de lotes, 0,1 s); `20261208_lotedodia_remessas_cruzam_meia_noite.sql`
  (3 dias de `liquidacao_processo` dos produtos de arquivo, 12,6 s);
  `20261208_lotedodia_fuso_data_criacao.sql` (o pagamento mais recente contra o `now()` do banco, 0,1 s).
- Código: `git -C ~/repos/platform-cessao show origin/master:<caminho>`, em `0dea9145c`.
