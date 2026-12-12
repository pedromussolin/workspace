# Tela única de lotes de liquidação, por etapa

Desenho de 11/12/2026, revisto no mesmo dia por três revisores (desempenho, correção e virada) em
duas rodadas, com as respostas do Pietro às perguntas da revisão (seção 7). Substitui as abas
"Fechamento de Lotes" e "Conciliação manual" da página `/liquidation-batches` por uma listagem só, em
que cada lote aparece pela etapa em que está. Card: a criar nesta sprint (seção 9). Linhas de código
valem contra: cessão `d2547fdc8` (branch da TS-6132), BFF `cacc437` (TS-6130), front `4b11a305`
(TS-6127).

## 1. Intenção

Fechar lote deixou de ser trabalho do operador: desde a D36 todo produto com configuração entra no
lote aberto na chegada, e o gatilho do produto (manual, agendado, automático) diz quando o lote vai
para a administradora. A página ainda conta a história antiga: uma aba para "fechar" e outra para
"conciliar", com listagens, status e permissões diferentes.

Pietro, 11/12: "aos poucos estamos matando esse comportamento esquisito de fechar lotes". A tela nova
mostra, para um fundo, todo lote de liquidação na etapa em que ele está, o que falta para ele andar e
quem precisa agir, com a fila que espera aprovação em evidência.

## 2. Objetivos e limites

**Objetivos**
- Uma tabela, uma linha por lote, com a etapa e o estado fino de cada um.
- Contagem por etapa no topo, e a fila de conciliação com o motivo de cada lote.
- As ações de cada etapa na linha do lote, com nomes que dizem o que fazem.
- Uma permissão para a página (`liquidation-batches`) no lugar das duas de hoje.

**Não objetivos**
- Mudar regra de fechamento, conciliação ou esteira. A tela chama as mesmas rotas de ação de hoje,
  com as travas da 5.5.3.
- Apagar as rotas antigas da cessão e do BFF e as roles antigas: isso vira o card de limpeza, depois
  da janela de rollback (seção 10).
- Corrigir os achados da seção 10, que viram propostas de card.

**Seria fracasso mesmo funcionando**
- Alguém perder acesso na virada da permissão, mesmo por uma hora.
- A tela ficar mais lenta que a aba "Conciliação manual" no fundo grande com um dia.
- "Excluir" com dois sentidos na mesma tela, como hoje, ou uma ação que apaga ou envia mais do que o
  diálogo disse.
- Um lote que pede ação sumir de vista.
- Linha com fileira de botões: a regra do menu `⋯` (5.5.4) vale desde a primeira versão.

## 3. Como funciona hoje [C]

Os inventários completos estão fora do repo, na pasta privada do projeto
(`agents/tela-unica/inventario-front-bff.md` e `inventario-cessao.md`). O que pesa no desenho:

- **Duas listagens.** "Fechamento" lê `GET /liquidacao/fake-batches` (`viewer.py:1119`,
  `RefactLiquidacaoRepository.listar_lotes_fake`, `refact.py:1348`): cada linha junta por `chave`, num
  FULL OUTER JOIN, o lote aberto e os pagamentos sem lote (avulsos) da mesma chave. A linha não traz
  `lote_id` nem `identificador`, e o `status` é o do pagamento (o lote aberto vira `cadastrado`).
  "Conciliação manual" lê `GET /liquidacao/lotes/reais` (`viewer.py:1239`, `repository.py:618-835`):
  uma linha por lote, `estado_atual` do lote, fundo e janela de datas obrigatórios, e esconde o lote
  aberto com `_lote_e_o_aberto_de_um_vigente()` (`repository.py:907`).
- **Lote aberto** é o `pendente` com vigente aberto. O mesmo critério está em três lugares:
  `repository.py:907`, `totais/calculo.py:91` e `refact.py:1264-1268`.
- **Fechar não muda o estado.** O lote sai do fechamento `pendente` com o vigente fechado. Depois do
  commit, a esteira roda `_rotear_conciliacao` (`framework/liquidacao/baixar.py:78-123`), que decide
  pelo par produto e fundo, não pelo gatilho:
  - conciliação `automatica`: vai para `aguarda_conciliacao` antes do corte, ou para
    `conciliacao_manual` depois dele (motivo `pos_horario_corte`);
  - conciliação `manual`: vai para `conciliacao_manual` (motivo `configurado_manual`);
  - sem conciliação: segue `pendente` e passa a `liquidando`.
- **`pendente` sem vigente aberto** existe. Aparece entre o commit do fechamento e a esteira, quando o
  envio falha (o backstop pega depois de 15 min e até 7 dias, `refact.py:500-502`), na volta da
  conciliação aprovada e no reenvio. Réplica, 11/12: 586.152 deles sem atualização há mais de 30
  dias, 187.963 com pagamento; 4.054 lotes têm `estado_atual` nulo.
- **Estados do lote** (`cessao/states/liquidacao.py:43-102`, 15 valores, coluna de texto livre):
  `pendente`, `aguarda_conciliacao`, `conciliacao_auto`, `conciliacao_manual`, `liquidando`,
  `liquidado`, `baixando_registro`, `registro_baixado`, `cobranca_baixada`, `callback`, `liberado`,
  `concluido`, `rejeitado`, `errado` e `descartado`.
- **As ações e as chaves de cada uma:**
  - fechar e excluir usam a `chave` e procuram o lote aberto dela na hora (`refact.py:2916-2935`,
    `3148`);
  - aprovar e recusar a conciliação (`/conciliacao/revisao/<uuid>/...`) e reenviar (`/reenviar`) usam o
    uuid do lote (`identificador`);
  - rejeitados (`/pagamentos/rejeitados`) usam o `id` inteiro.
- **A exclusão de uma linha** apaga os pagamentos pendentes da linha, inclusive os do lote aberto
  dela (`_motivo_para_pular_liquidacao`, `refact.py:5314-5330`). Na chave `origem:` ela exige `data` e
  apaga um dia só (`refact.py:3304-3314`).
- **Na chave `proc:`,** fechar e excluir agem na remessa em todos os fundos (`refact.py:5734-5746`,
  `3324-3325`); uma remessa tem um produto só (`:5747-5749`).
- **`/reenviar`** volta o lote de qualquer estado a `pendente` (`tasks/liquidacao_lote.py:96-118`). A
  tela de hoje só oferece "Reprocessar" no `errado` (front `batch-actions.ts:7-11`).
- **`motivo_conciliacao`** existe no lote (`models.py:5944`), com o texto de tela em
  `api/liquidacao/descricao_conciliacao.py`. Nenhuma das duas listagens o devolve.
- **Totais dos lotes (TS-6135):** estão na base (`c2dbbe4ef`, migration `f6135a7c2e41`), com a
  leitura atrás dos interruptores `lotes_reais` e `pagamentos_do_lote` e o horizonte de 183 dias. A
  TS-6137 (as remessas pelo índice do lote) não está na base: vai na release 20261214.
- **Permissões no BFF** (`src/shared/utils/permissions.py:262-285`):
  - `liquidation-fake-batches`: `read`, `delete`, `run`;
  - `liquidation-real-batches`: `read`, `reprocess`, `approve`.

  A regra do BFF (`.ai/rules/permissions.md`, D129): página de uma área usa o próprio prefixo como
  escopo. A troca de escopo tem roteiro próprio (5.6). A role só chega à sessão no login ou na
  renovação do token, cerca de 1 h (`users.py:272,304-311`).
- **Réplica, 30 dias até 11/12** (consultas no fim):
  - nos produtos de gatilho manual, 3 de cada 4 lotes fechados foram aprovados pela rotina no corte, e
    13% foram aprovados na tela uns 2 minutos depois de fechar;
  - nos de gatilho automático, a fila manual recebeu 125 lotes de 1 produto com fundo que concilia à
    mão (`configurado_manual`), 69 de 2 produtos que chegaram depois do corte e 1 por saldo
    insuficiente. Estavam parados 15 lotes de gatilho automático e 2 de gatilho manual.

## 4. Abordagens

- **B, escolhida.** A cessão devolve numa listagem só o lote aberto e os fechados, com a etapa de
  cada um. O BFF ganha uma rota de leitura e uma permissão única, e o front vira uma tabela com filtro
  por etapa. Custa cessão, BFF e front, mais a troca de permissão. Dá a mesma linha em todas as
  etapas e encerra o legado de "fechar lote".
- **C, descartada.** Abas por etapa sobre as duas listagens de hoje, só no front. Saía no mesmo dia,
  mas mantinha duas formas de linha e duas permissões, e a etapa Aberto continuaria sendo a "linha
  fake".
- Pietro, 11/12, escolheu B e escolheu fazer nesta sprint. A permissão é uma só, nova (opção (b) da
  pergunta 1), no lugar das duas.

## 5. O desenho

### 5.1 As etapas

O critério de aberto é o da L1 (`_lote_e_o_aberto_de_um_vigente`, `repository.py:907-922`): lote
`pendente` com vigente aberto. Todo o resto é fechado, inclusive o `pendente` sem vigente nenhum.

| Etapa | Estados | Pílula |
|---|---|---|
| Aberto | `pendente` com vigente aberto | "Aberto" |
| Em conciliação | `aguarda_conciliacao`, `conciliacao_auto`, `conciliacao_manual` | o estado, e o motivo numa segunda linha |
| Em liquidação | `pendente` sem vigente aberto e atualizado há até 15 min; `liquidando`, `liquidado`, `baixando_registro`, `registro_baixado`, `cobranca_baixada`, `callback`, `liberado` | o estado; o `pendente` aparece como "Na fila de envio" |
| Concluído | `concluido` | "Concluído" |
| Com problema | `errado`; `pendente` sem vigente aberto e atualizado há mais de 15 min; `rejeitado`; estado nulo ou fora dos 15 (o ELSE do CASE) | "Errado"; "Envio atrasado"; "Rejeitado", em tom neutro, porque é final; "Estado desconhecido" |
| (fora da tela) | `descartado` | não tem pagamento, e a listagem exige pagamento do fundo |

- [minha decisão] A etapa que a proposta anterior chamava "Enviado à administradora" passa a se
  chamar "Em liquidação", porque também guarda o `pendente` que ainda não foi à administradora.
- Os 15 min são os do backstop, que reenvia depois desse prazo e por até 7 dias. Passado isso, o lote
  é "Envio atrasado": alguém precisa olhar.
- Num fundo com conciliação, o lote enviado passa por "Em liquidação" por segundos antes de ir para
  "Em conciliação". Aceito: a etapa é a do momento.
- A etapa é calculada na cessão, num `CASE` no SQL com ELSE, para que filtro, contagem e ordenação
  saiam do banco. O BFF devolve a etapa como texto (`stage`), sem enum fechado, para que um valor novo
  não derrube a resposta.

### 5.2 A listagem na cessão

Uma rota nova no `refact.py` (diretriz do projeto: código novo da liquidação vai lá, em rota própria):
`GET /liquidacao/lotes-por-etapa`, com `@consulta_replica`. Ela reaproveita a consulta da L1
(`RepositoryLiquidacao.get_lotes`), com o filtro do lote aberto atrás de um parâmetro. Tudo é novo e
opcional, e só nesta rota: a cessão sobe antes e convive com o BFF e o front de hoje (5.7).

**Parâmetros:**
- `fundo_id`, obrigatório; `produto_id[]`; `etapa[]`; `estado[]` (filtro fino dentro da etapa);
- visão por data: `data_inicio` e `data_fim`, obrigatórios, sem teto para trás, valem só para os
  lotes fechados;
- `proc_id[]`: no lugar da janela de datas, como na L1 (`repository.py:682-683`), para "Ver os lotes
  da remessa";
- visão de pendências: `pendencias=true` e `pendencias_desde` (padrão: 30 dias antes de hoje; no
  máximo 90; mais antigo devolve 400);
- `page`, `per_page` (1 a 50, padrão 20) e `sort`.

**As duas pernas:**
- *Abertos:* vigentes com `fechado = false` do fundo (`vigente.fundo_id`, sem a cadeia
  parcela/contrato), em qualquer data, juntados ao lote `pendente`, com pelo menos um pagamento,
  conferido por EXISTS e não por soma.
- *Fechados:* a L1 de hoje, com a janela de datas, o pertencimento ao fundo
  (`_real_batch_belongs_to_fund`) e os totais da TS-6135.

Os valores (quantidade e soma) são calculados só para as linhas da página, depois do LIMIT.

A perna dos abertos não passa pela janela de datas: um lote aberto nascido há dias continua sendo o
que ainda não saiu. Todos os fechados seguem a janela, inclusive os em conciliação e os com problema
(Pietro, 11/12, opção (b): "como a aba de hoje").

**Visão de pendências:** com `pendencias=true`, a janela de datas não vale e a perna dos abertos não
entra. A perna dos fechados traz só os lotes que esperam alguém: `aguarda_conciliacao`,
`conciliacao_auto`, `conciliacao_manual`, `errado` e o "Envio atrasado", com `data_atualizacao` desde
`pendencias_desde` (Pietro, 11/12, opção (a)). Pela atualização, o lote que voltou a falhar aparece
mesmo nascido há meses. Na réplica, 30 dias trazem 101 lotes desses estados em todos os fundos, e o
filtro sem índice custa 99 ms; 90 dias trazem 13.706, por isso o teto.

**Totais:**
- A rota lê o interruptor `lotes_reais` da TS-6135, sem migration nova (a tabela de interruptores só
  aceita as três listagens dela, `f6135a7c2e41:73-74`).
- Lote com total guardado: lê o total.
- Lote sem total (o aberto, o recém-enviado, ou com o interruptor desligado): quantidade e soma pelo
  índice do lote (`SOMAS_PELO_INDICE_DO_LOTE`, `totais/leitura.py:66-77`; 106 ms no lote de 276.645
  pagamentos). As remessas dele vêm como "calculando", e viram "indisponível" se o total não chegar.
  Nunca a leitura por pagamento, que custa minutos a frio.
- Lote fora do horizonte de 183 dias: a linha sai sem valor e com as ações. O diálogo de aprovação
  calcula o valor do lote que vai aprovar.

**Campos de cada linha:** `lote_id`, `identificador`, `liquidacao_id`, `fundo_id`, `fundo_nome`,
`produto_id`, `produto_nome`, `valor_pago`, `qtd_registros`, `estado_atual`, `data_criacao`,
`data_atualizacao`, `proc_id`, mais:
- `qtd_remessas` e até 20 remessas, no lugar da lista inteira de `proc_ids` (um lote grande tem até
  ~250 mil remessas);
- `etapa`;
- `motivo_conciliacao`, com o texto de `descricao_conciliacao.py`;
- `conciliacao`, o modo do par produto e fundo (`nao_aplica`, `automatica` ou `manual`), por JOIN em
  `produto_fundo` no próprio comando, não por consulta por linha. Decide o nome do botão Enviar;
- só no lote aberto:
  - `chave`, de `_chave_do_vigente_aberto` (`refact.py:1177-1200`), que conhece o `proc:`, e não de
    `texto_da_chave_do_vigente`;
  - `dia`, de `vigente.dia`, nulo quando o interruptor do lote do dia está desligado;
  - `gatilho`;
  - `proximo_envio`: a `proxima_execucao_em` do agendamento do produto (a mesma que o agendador usa;
    `fechamento_por_horario.py:190`); nula nos outros gatilhos e com o agendamento desligado. É
    previsão, não promessa: a tela escreve "previsto para".

Sai `lotes_da_remessa`, que conta um fundo só e custa 6,8 s; o selo de remessa partida vai para o
detalhe (`modelos.py:67-73`).

A resposta traz também `contagem_por_etapa`, com as cinco etapas, contadas sobre os mesmos filtros
menos o de etapa. Assim os números do topo não mudam quando o operador troca de etapa.

**Ordenação padrão** [minha decisão]: pela ordem das etapas (Aberto, Em conciliação, Com problema, Em
liquidação, Concluído), depois `data_criacao` desc, com desempate pelo `identificador`. Em Pendências,
`data_atualizacao` asc: o parado há mais tempo primeiro. Os outros campos ordenáveis são os da L1.

**Chave `proc:`:** uma remessa pode ter vários vigentes abertos, um por produto, fundo e originador,
inclusive em outros fundos. Aqui viram várias linhas, uma por lote do fundo filtrado; enviar ou
excluir qualquer uma age na remessa inteira, em todos os fundos (5.5.3).

**Custo e limites:**
- `statement_timeout` de 30 s na rota, abaixo dos 60 s do BFF. Estouro devolve 504, nunca lista
  vazia.
- A contagem por etapa é um `count(*) FILTER` por etapa sobre as duas pernas, antes do LIMIT, no mesmo
  comando. Ela lê só o que a regra do fundo já lê; não pode acrescentar leitura de pagamento.
- A regra do fundo domina a perna dos fechados a frio (4,48 s no fundo A). A poda por `produto_fundo`
  (procurar a remessa de outro fundo só quando o produto está ligado ao fundo) a leva a ~0,1 s, mas
  só entra depois de uma validação na réplica dar zero: nenhum lote nos estados que pedem ação, sem
  janela, com pagamento de fundo não ligado ao produto do lote. Sem a validação, a poda fica de fora.
- Quente, a consulta proposta (as duas pernas e a contagem) custou 49 ms no fundo A.
- **Medir** na réplica antes da produção (5.7): a página de 20 do fundo A a frio no máximo como a L1
  de hoje (4,5 s), os avulsos de 1 dia e Pendências com 90 dias.

### 5.3 Pagamentos sem lote

Os avulsos (pagamentos com `liquidacao_lote_id` nulo) não são lote, então ficam fora da tabela. Acima
dela, só na visão por data, um aviso: "N pagamentos aptos sem lote neste fundo em DD/MM", com o botão
"Ver".

- **Data:** o aviso e o modal seguem a data da visão, como a aba de hoje (Pietro, 11/12, opção (a)).
  Sem data, a contagem lê os ~1,03 milhão de avulsos de todos os fundos (~4 min a frio); com um dia,
  0,21 s. Um contador geral, de qualquer data, vira card (seção 10).
- **Na cessão:** `GET /liquidacao/fake-batches` ganha `somente_avulsos=true`, que desliga a perna do
  lote aberto e liga um `statement_timeout` de 20 s só nessa forma. A resposta ganha
  `total_pagamentos`, a soma dos aptos de todas as linhas, calculada antes do LIMIT, como o
  `total_count`; o aviso diz também "N aguardando a cessão" para os não aptos.
- **Estouro:** o aviso mostra "Não foi possível contar os pagamentos sem lote", com "Tentar de novo".
  Nunca some, porque sumir passaria por zero.
- **No front:** "Ver" abre um modal com a listagem de hoje, linha por chave e dia, com as ações de hoje
  ("Enviar", que é o fechamento pela chave e cria o lote, e "Excluir pagamentos", por dia) e o mesmo
  acompanhamento de "Fechando…".
- **Avulso cuja chave tem lote aberto:** "Enviar" nessa linha levaria junto o lote aberto. A cessão
  marca a linha com `tem_lote_aberto`, calculado depois do LIMIT com o mesmo predicado da perna dos
  abertos (vigente aberto, lote `pendente` com pagamento) e a mesma semântica de chave do fechamento:
  todas as origens em `origem:`, todos os fundos em `proc:`, e o `dia` quando há. Custo: 94 ms no fundo
  com 27 mil vigentes.
  - Nessa linha o modal tira o "Enviar" e diz "Os aptos vão junto quando o lote aberto desta chave for
    enviado".
  - "Excluir pagamentos", por dia, continua: o não apto e o de renegociação nunca entram no lote, e sem
    ela ficariam presos.
- **"Enviar" no lote aberto** é o fechamento de hoje pela chave [C]: fecha o lote e leva os avulsos
  aptos da mesma chave. O diálogo diz o que vai junto conforme o interruptor e a chave:
  - com o dia: "o lote e N pagamentos aptos sem lote de DD/MM";
  - sem o dia (interruptor desligado, como em produção): "o lote e os pagamentos aptos sem lote desta
    chave, de qualquer data", sem número, porque contar todas as datas custa a varredura acima;
  - em `proc:`: o número exato, da contagem da remessa (5.5.3).
- **"Trazer pagamentos de dias anteriores"** é a marcação da P9 e da P7 (desenho 30, 4.10). O padrão é
  "um lote por dia" (P7), e "tudo no lote da linha" (P9, `avulsos_desde` no fechamento) é a opção.
  - O backend da P9 já existe; o da P7 (prévia, pedido e job) é a TS-6128.
  - A cessão diz por linha se a marcação pode (`refact.py:4199-4310`), e o front só mostra o item
    quando pode.
  - [minha decisão] O item do `⋯` entra com o front da P7, nesta tela, e não na primeira entrega deste
    card. Sem a P7, o diálogo ficaria sem o padrão que o Pietro decidiu.

### 5.4 BFF

- **Permissão:** sai a 5.6.
- **Rota nova:** `GET /operations/liquidation/batches`, com `liquidation-batches:read`.
  - Parâmetros: `fund`, `products`, `stage`, `status`, `date`, `proc_id`, `view` (`by-date` ou
    `pending`), `since`, `page`, `per_page` e `sort`. Em `view=pending`, `date` é ignorado. `since`
    mais antigo que 90 dias devolve 422.
  - Resolve os produtos do parceiro (`scope.resolve_assignment_products`, como as listagens de hoje).
  - Devolve as linhas com `stage` e `stage_label` (texto), `status` e `status_label` (um mapa único dos
    15 estados, com rótulo neutro para o desconhecido), `conciliation_reason` e
    `conciliation_reason_text`, `conciliation_mode`, `remittances_count` e `remittances`, `key`, `day`,
    `trigger`, `next_send_at`, e `stage_counts`.
- **Rota nova:** `GET /operations/liquidation/standalone-payments`, com `liquidation-batches:read`,
  que chama `/fake-batches?somente_avulsos=true` com a data e devolve as linhas de hoje mais
  `total_payments`, `waiting_assignment` e `has_open_batch`. Se a cessão não devolver esses campos (uma
  versão antiga ignora o parâmetro, `viewer.py:1009-1015`), responde 502, e nunca a listagem inteira.
  Tem teste de parceiro: só os produtos dele.
- **Estouro da cessão:** o 504 vira um erro próprio do BFF ("a consulta demorou demais"), sem nova
  tentativa automática.
- **Rotas de ação:** ficam onde estão (`fake-batches/close`, `close/status`,
  `close/standalone-payments`, `DELETE /batches`, `real-batches/approve`, `refuse`, `reprocess`, `cnab`,
  `balance`, `payments`, `payments/rejected/export`). Passam a pedir `liquidation-batches:<ação>`. O
  `payments_reader` (`viewer.py:71-85`) vira só `liquidation-batches:read`. Mudanças:
  - `close` e `DELETE /batches` aceitam o `identifier` do lote aberto, opcional, porque a Configuração
    do produto manda só `{product_id, key}` (`fake-batch-close.service.ts:24-30`);
  - `DELETE /batches` aceita `batch` (o lote aberto inteiro, 5.5.3);
  - `reprocess` manda `estado_esperado=errado`.
- **As listagens antigas ficam:** `GET /fake-batches` e `GET /real-batches` continuam, com
  `liquidation-batches:read`, até o card de limpeza. Sem elas, o front antigo daria 404 entre os
  deploys, nas abas já abertas e no rollback do front (`batches.service.ts:34`). O stub
  `GET /fake-batches/export` sai.
- **Todos os consumidores dos escopos que saem** passam para o novo, inclusive o "Fechar e trocar" da
  Configuração do produto (`product-settings.page.ts:35,243-248`), que hoje pede o escopo antigo e
  ficaria desabilitado em silêncio: o `canRun` engole o erro e o `grants` aceita escopo fora do
  catálogo (`permissions.py:846-863`).

### 5.5 Front

#### 5.5.1 A página

Rota e título ficam: `/liquidation-batches`, "Lotes de Liquidação". Saem o seletor de abas e os
componentes `close-batches` e `manual-reconciliation`. Os pedaços que servem vão para a feature: o
detalhe do lote (`batch-detail`), as tabelas de pagamentos, o `review-dialog`, o download do CNAB, o
acompanhamento do fechamento e o que a TS-6137 trouxe para o lote do dia em `close-batches`.

```
Lotes de Liquidação
[Fundo ▾]  [Produtos ▾]  ( Por data | Pendências )  [Data do lote: 11/12/2026 ▾]

Todas 48   Aberto 6   Em conciliação 3   Com problema 1   Em liquidação 21   Concluído 17

(!) 214 pagamentos aptos sem lote neste fundo em 11/12.                              [Ver]

Lote        Data         Produto  Pagtos  Valor         Etapa
4c1e…       Dia 11/12    Prod A     120   R$ 85.000,00  Aberto · previsto para 16:00   [Enviar] [⋯]
9a07…       11/12 09:12  Prod B      44   R$ 30.100,00  Em conciliação                 [Aprovar] [⋯]
                                                         Chegou depois do horário de corte
77d2…       10/12 17:40  Prod A      12   R$  4.210,00  Com problema · Errado          [Reprocessar]
1f9b…       11/12 08:01  Prod C      80   R$ 52.300,00  Em liquidação · Liquidando
```

- **Filtros:**
  - fundo, obrigatório como hoje;
  - produtos;
  - visão, "Por data" (padrão) ou "Pendências". É a "outra aba só com esses em estado transitório"
    que o Pietro propôs em 11/12. Vira um alternador e não uma aba, porque no BFF cada aba tem uma
    permissão própria (D129), e a página ficaria com duas de novo;
  - em "Por data": "Data do lote", sem teto para trás, com a dica "Lotes abertos aparecem em qualquer
    data";
  - em "Pendências": "Desde DD/MM" no lugar da data (padrão: 30 dias; no máximo 90), uma coluna "Parado
    há" (de `data_atualizacao`) e o aviso de avulsos some;
  - etapa, num grupo de botões com a contagem de cada uma. "Todas" é o padrão [minha decisão];
  - estado, um filtro secundário que aparece quando uma etapa está escolhida (`status`). Hoje a aba de
    conciliação filtra por estado, e "Em liquidação" junta oito.
- **Etapas em destaque:** "Em conciliação" com número maior que zero usa o tom de atenção; "Com
  problema", o de perigo.
- **Busca:** uma espera de 300 ms depois de cada mudança de filtro antes de buscar. Uma resposta que
  chega depois de outra mais nova nunca preenche a tabela.
- **URL:** `fund`, `products`, `view`, `date` (ou `since`, em Pendências), `stage`, `status`, `sort`,
  `page` e `detail` (o `identifier` da linha aberta). O `tab` sai: um link antigo com a aba de
  conciliação abre "Pendências", e com a de fechamento, "Por data". Um `since` além de 90 dias é
  cortado para 90, sem erro.

#### 5.5.2 A linha

- **Lote:** o começo do `identifier`.
- **Data:** no lote aberto, o selo "Dia DD/MM" quando há `day`; nos outros, a `data_criacao`.
- **Produto, Pagamentos e Valor.** Sem valor fora do horizonte de 183 dias.
- **Etapa:** a pílula da etapa com o estado fino ao lado ("Em liquidação · Liquidando").
- **No lote aberto, quando sai:**
  - manual: "Envio manual";
  - agendado: "previsto para HH:MM" ou "previsto para DD/MM às HH:MM";
  - automático: "sai quando a remessa completar".
- **Em conciliação:** o texto do motivo numa segunda linha; em `conciliacao_auto`, há quanto tempo o
  lote está no estado, para o operador acionar o time se a rotina do corte não andar.
- **Fechando ou excluindo:** a linha mostra "Fechando…", "Excluindo…" ou "Falha ao fechar", com o
  acompanhamento de hoje (`close/status` pelas chaves das linhas abertas da página).
- **Coluna Fundo:** sai, porque o filtro já fixa o fundo.
- **Cores:** o mapa de estados vira um só, e os estados que hoje caem no neutro ganham cor pela etapa.
  `rejeitado` e "Estado desconhecido" ficam neutros.

#### 5.5.3 As ações por etapa

| Etapa e estado | Botão | No `⋯` |
|---|---|---|
| Aberto | "Enviar à administradora" (sem conciliação) ou "Enviar para conciliação" (com) | "Trazer pagamentos de dias anteriores" (com a P7); "Excluir pagamentos" |
| `aguarda_conciliacao` | "Aprovar" (antes do corte, como hoje: `aprovar_antes_do_corte`) | |
| `conciliacao_auto` | (a rotina do corte está avaliando: sem ação) | |
| `conciliacao_manual` | "Aprovar" | "Recusar conciliação" |
| `errado` | "Reprocessar" | |
| demais, inclusive "Envio atrasado" | | |

- **Enviar:** chama `fake-batches/close` com a `chave` e o `identifier` do lote. Se o lote aberto da
  chave já não for aquele (a tela estava desatualizada), a cessão responde 409 dentro da trava do
  fechamento (`refact.py:2765`), e a tela pede para recarregar. A confirmação diz:
  - o destino, pelo modo de conciliação: vai à administradora; ou entra na conciliação automática
    antes do corte; ou espera aprovação na tela;
  - o que vai junto (5.3).

  Depois do envio, o lote pode sair da data na tela (ele nasceu em outro dia). Um aviso "Lote enviado"
  traz o link "Ver o lote", que abre a data dele com o detalhe aberto.
- **Excluir pagamentos:** o "Excluir" da aba Fechamento, com motivo, mas pelo lote: `DELETE /batches`
  com o `batch`, que apaga os pagamentos pendentes do lote aberto pelo `liquidacao_lote_id`, pelo
  índice do lote e em blocos. Hoje a exclusão pela chave `origem:` apaga um dia só, e com o interruptor
  desligado o lote junta vários dias: o resto iria à administradora. A cessão responde 409 se o lote
  mudou. Os avulsos não entram (eles se excluem pelo modal, por dia): o predicado da chave sem dia
  varre 1,03 milhão a cada bloco. O diálogo diz "N pagamentos do lote (dias A a B)".
- **Chave `proc:`:** ao abrir o diálogo de "Enviar" ou de "Excluir", o front pede a contagem da
  remessa pelos vigentes (`proc_id`, sem fundo): lotes abertos, fundos e avulsos (~0,57 s). O texto é
  "N lotes abertos em M fundos", sem afirmar um destino só.
- **Recusar conciliação:** o "Excluir lote" da aba Conciliação. Muda de nome porque recusa e mantém
  os registros.
- **Aprovar:** como hoje. O diálogo mostra o valor do lote, calculado na hora quando a linha não tem.
- **Reprocessar:** como hoje, com `estado_esperado=errado`. A cessão confere o estado no serviço e na
  tarefa, antes do `to_pendente()`, e responde 409 quando o lote está em outro estado: numa tela
  desatualizada, o reenvio faria uma segunda baixa. O parâmetro é opcional, e o reenvio manual de hoje,
  sem ele, continua (Pietro, 11/12, opção (a): neste card).

Tudo que hoje está no detalhe continua no detalhe: CNAB, ver os lotes da remessa (pelo `proc_id`),
exportar rejeitados, saldo e métricas.

#### 5.5.4 Regra do menu `⋯` (nova, para o front todo)

Pietro, 11/12: "quando tiver mais de 3-4 ações virar uns 3 pontinhos com todas as ações, disso virar
um padrão no front [...] senão vamos enfiar um monte de botão ali, comer espaço de tela e ficar
confuso pro user".

- [minha decisão, dentro do "3-4"] Com 3 ações ou mais na linha, só a ação principal do estado fica
  como botão, e as outras vão para o `⋯` (`app-menu`, `shared/ui/menu`).
- A destrutiva vai por último no menu.
- Abrir os detalhes da linha não conta como ação.
- No celular vale a regra de hoje (`.ai/rules/responsive.md:37`): o botão e o `⋯` vão para o pé do
  cartão.
- A regra entra no `.ai/rules/` do front, com a frase do Pietro como registro, no PR desta tela.
  As telas que hoje têm 3 ou mais botões na linha viram proposta de card.

Com o botão "Aprovar" e o `⋯` com "Recusar conciliação", a linha de `conciliacao_manual` fica dentro
da regra: duas ações seriam botões, mas a recusa é destrutiva. [minha decisão] A recusa fica no menu
mesmo com duas ações.

#### 5.5.5 Detalhe da linha

O mesmo do lote real de hoje (2.3 do inventário), para qualquer etapa: pagamentos ativos e rejeitados
por `lote_id`, com o filtro e o link para o contrato de hoje (`pages.py:110`), métricas e o selo de
remessa partida. O painel de saldo ("Conciliação financeira") aparece só em "Em conciliação". No lote
aberto, os pagamentos vêm pelo `lote_id`, porque o lote aberto é um lote real, e o CNAB não aparece:
ele só existe depois do envio.

#### 5.5.6 Estados da tela

- Carregando.
- Vazio: "Nenhum lote nesta etapa.", com a dica de trocar a data quando a etapa não é Aberto.
- Erro, com "Tentar de novo". O estouro de tempo é um erro ("A consulta demorou demais"), nunca uma
  lista vazia.
- Sem acesso: uma permissão só.
- Sem ações: sem `run`, `delete`, `approve` ou `reprocess`, somem os botões; a leitura continua.

### 5.6 A permissão nova e a virada

- **Catálogo:** `liquidation-batches`, "Lotes de Liquidação", com as ações `read` (lista, pagamentos,
  saldo, extrato, CNAB e exportar), `run` (enviar e trazer pagamentos de dias anteriores), `delete`
  (excluir pagamentos), `approve` (aprovar ou recusar a conciliação) e `reprocess`.
- **Os escopos antigos** `liquidation-fake-batches` e `liquidation-real-batches` saem do catálogo e
  das rotas no BFF. Um escopo fora do catálogo derruba o BFF ao importar (`permissions.py:827-843`),
  então nenhuma rota fica para trás sem o teste pegar. `FRONTEND_ROUTE_PERMISSIONS` da página passa a
  pedir só o escopo novo; no front, a constante vai para `shared/data-access/liquidation-batches/`, e
  os dois `*.permissions.ts` saem.
- **Correspondência** (regra "ninguém perde nada"):

  | Role antiga | Role nova |
  |---|---|
  | `liquidation-fake-batches:read` | `liquidation-batches:read` |
  | `liquidation-real-batches:read` | `liquidation-batches:read` |
  | `liquidation-fake-batches:run` | `liquidation-batches:run` |
  | `liquidation-fake-batches:delete` | `liquidation-batches:delete` |
  | `liquidation-real-batches:approve` | `liquidation-batches:approve` |
  | `liquidation-real-batches:reprocess` | `liquidation-batches:reprocess` |

  Consequência aceita na escolha (b): quem tinha só uma das leituras passa a ver as duas metades.
- **Parceiro:** a leitura dos lotes reais abre rotas que não conferem se o lote, o fundo ou a remessa
  são do parceiro (o bug B2: `payments?lote_id=`, saldo, extrato, CNAB e exportação de rejeitados,
  `tests/test_arch_partner_scope.py:180-205`). Com a correspondência, quem só tinha a leitura do
  Fechamento passa a alcançá-las. A tela é só interna por enquanto (Pietro, 11/12), mas fica a
  conferência: antes de criar as roles em produção, listar no Controle de acesso quem tem
  `liquidation-fake-batches:read` e não tem `liquidation-real-batches:read`, filtrando por organização
  de parceiro.
  - Ninguém de parceiro: a GMUD registra a conferência e a data.
  - Alguém de parceiro: o B2 é corrigido nessas rotas antes da virada, ou essa pessoa só ganha a role
    nova depois da correção.
- **Virada, em cada ambiente** (o Pietro cria as roles durante o deploy: "Eu crio durante o deploy",
  11/12):
  1. Criar as roles novas e copiar as atribuições com um script no molde do `lastros-roles.sh` da
     troca anterior: simula, depois grava; quem tem a antiga, pessoa ou grupo, ganha a nova da mesma
     linha; não apaga nada.
  2. Go/no-go no Controle de acesso: as contagens de cada role nova batem com as antigas, 5 min depois
     da última escrita.
  3. O BFF sobe pelo menos 1 h depois das roles, porque a role só chega à sessão no login ou na
     renovação do token. Em produção, depois das 14:00 (o corte da conciliação), sem agendado na hora
     seguinte, para que um 403 não pegue o "Aprovar" antes do corte.
  4. Plano B para quem receber 403: sair e entrar de novo.
  5. As roles antigas só saem no card de limpeza, numa data da GMUD depois de uma semana de produção,
     com aviso a quem administra o Azure. Até lá, o rollback não precisa recriar nada.
- **Regra do BFF:** a seção "Troca de escopo ou de ação" do `.ai/rules/permissions.md` muda junto,
  no PR do BFF deste card: roles criadas pelo menos 1 h antes do BFF, e as antigas apagadas só depois
  de uma semana de produção (Pietro, 11/12, opção (a)).

### 5.7 Pré-condições e ordem de deploy

**Pré-condições, em cada ambiente** (a tela lê os totais; sem eles, a página de 20 do fundo A soma
252.904 pagamentos, ~170 s estimados):
- a release 20261214 no ar, com a TS-6137;
- a fila dos totais no `CELERY_WORKER_QUEUES` (`totais-dos-lotes.md:86-88`);
- a carga dos totais feita, em quantas noites precisar;
- os interruptores de leitura `lotes_reais` e `pagamentos_do_lote` ligados.

Por isso a tela não sai na mesma janela da 20261214: vai na release seguinte.

**Sandbox:**
1. Merge da release 20261214, a fila, a carga e os interruptores.
2. A cessão da tela, conferida com o BFF e o front de hoje (as abas antigas continuam funcionando).
3. As roles (5.6, passos 1 e 2).
4. Pelo menos 1 h depois, o BFF; depois, o front.
5. Validação: com um usuário só com as roles novas, com o interruptor do lote do dia desligado e
   ligado (a produção está desligada), e uma chamada real a cada rota.

**Produção:**
1. Medição na réplica com a leitura ligada (go/no-go, 5.2).
2. A conferência do parceiro (5.6).
3. A cessão, conferida no Datadog.
4. As roles, pelo Pietro, com o go/no-go.
5. O BFF, depois das 14:00 e pelo menos 1 h depois das roles, conferido no Datadog: 403, 404, 405, 5xx
   e latência.
6. O front, com as três marcas num commit.
7. Conferência por perfil, com um usuário real, inclusive o "Fechar e trocar" da Configuração do
   produto.
8. Aviso aos operadores: recarregar a página e, com 403, sair e entrar.

**Rollback:** front, depois BFF, depois cessão. As roles novas ficam; as antigas só saem na limpeza.

**A GMUD lista:** sem mudança no banco; as cinco roles novas e a correspondência, com as contagens de
antes e de depois; o plano acima; o estado dos interruptores do lote do dia e dos totais; a data da
conferência do parceiro; a data da limpeza.

## 6. Testes

- **Cessão:**
  - a etapa de cada um dos 15 estados, do estado nulo e de um fora dos 15, e do `pendente` com
    vigente aberto, sem vigente há até 15 min e há mais;
  - o lote aberto de outro dia aparece com qualquer janela; o fechado, só na janela; `proc_id[]` no
    lugar da janela;
  - a contagem por etapa ignora o filtro de etapa e soma "Todas";
  - a `chave` do aberto com e sem dia e em `proc:`; a remessa com vigentes em dois fundos;
  - `conciliacao` nos três modos; `proximo_envio` no agendado;
  - Pendências: sem janela de criação, os cinco critérios, por `data_atualizacao`, 400 além de 90 dias,
    sem a perna dos abertos;
  - totais: com total, sem total (soma pelo índice), fora do horizonte e com o interruptor desligado;
  - `somente_avulsos` com data, `total_pagamentos`, o limite de 20 s e `tem_lote_aberto` com dia, sem
    dia, em `origem:` e em `proc:`;
  - `close` e a exclusão com `identificador` de outro lote: 409; a exclusão pelo lote num lote de dois
    dias apaga os dois dias e nenhum avulso;
  - `/reenviar` com `estado_esperado` diferente do atual: 409, sem mudar o lote;
  - os dois estados do interruptor do lote do dia;
  - o estouro de tempo devolve 504;
  - a rota de hoje (`/lotes/reais` e `/fake-batches` sem os parâmetros novos) devolve o mesmo de antes.
- **BFF:**
  - as rotas novas, os parâmetros, o mapeamento de etapa e estado e o rótulo do desconhecido;
  - toda rota do módulo pede `liquidation-batches:<ação>` e recusa as roles antigas; as listagens
    antigas continuam respondendo com a role nova;
  - um usuário só com as roles novas faz tudo o que fazia com as antigas;
  - `standalone-payments` com parceiro, e o 502 sem os campos novos;
  - o 504 da cessão vira o erro próprio, sem nova tentativa;
  - o catálogo e o `FRONTEND_ROUTE_PERMISSIONS`.
- **Front:**
  - as ações por etapa e estado, a regra do `⋯` e o filtro de etapa com as contagens;
  - os diálogos de "Enviar" (com dia, sem dia e `proc:`), de "Excluir pagamentos" e o 409;
  - o aviso de avulsos, o estouro dele e o modal;
  - o acompanhamento de "Fechando…" e o aviso "Lote enviado" com o link;
  - a espera de 300 ms e a resposta velha descartada;
  - os estados da 5.5.6, com o estouro como erro;
  - os links antigos com `tab` e o `since` além de 90 dias;
  - "Fechar e trocar" com o escopo novo;
  - prints do smoke e revisão de tela por agente novo (`review-screen`).

## 7. Decisões do Pietro (11/12)

- Tela única por etapa; o gatilho diz quando o lote vai; fechar deixa de ser ação do operador.
- Lote aberto de fundo com conciliação: dois passos, "Enviar para conciliação" e depois "Aprovar".
- Abordagem B; código nesta sprint; uma permissão nova no lugar das duas.
- Menu `⋯` como regra do front quando a linha tem muitas ações.
- Sem "Aprovar agora" na confirmação de "Enviar para conciliação": "eles podem ter que clicar duas
  vezes, sem problemas". O envio é assíncrono e o lote só entra na conciliação quando a esteira roda,
  então um aprovar em seguida no BFF encontraria o lote ainda `pendente`.
- Os lotes fechados, inclusive em conciliação e com problema, seguem a data escolhida, como a aba de
  hoje (opção (b)). Os parados ficam numa visão à parte, a de Pendências (5.5.1).
- Roles no Azure: "Eu crio durante o deploy".
- Depois da revisão:
  1. o aviso e o modal de avulsos seguem a data da visão, e o contador geral vira card (a);
  2. a trava do `/reenviar` (`estado_esperado`) entra neste card (a);
  3. "essa tela é apenas interna por enquanto, mas devíamos verificar isso, de fato": a conferência
     do parceiro entra no deploy (5.6);
  4. Pendências pela última atualização, com teto de 90 dias e o "Envio atrasado" (a);
  5. a regra de troca de escopo do BFF muda: roles pelo menos 1 h antes do BFF, e as antigas só depois
     de uma semana de produção (a).

## 8. O que fica para quem constrói

- A forma do SQL das duas pernas (UNION ALL ou CTE), desde que o custo da 5.2 se confirme.
- Os nomes internos das funções e dos schemas.
- A redação final dos diálogos, a partir dos textos de hoje, e a revisão de tela.
- Como o front reaproveita `batch-detail` e o acompanhamento do fechamento.
- Quantos minutos até as remessas "calculando" virarem "indisponível".

## 9. Card e ordem

- Card novo nesta sprint, criado pelo `/card`: "Tela única de lotes de liquidação por etapa", com
  cessão, BFF e front. O código fica pronto na sprint; a produção espera as pré-condições (5.7).
- **Base:** cada repositório parte da união da base de hoje com a `release/20261214`. Sem ela, faltam
  a TS-6137 e o parser do parceiro (`74bd2766c`) na cessão, a TS-6133 e a TS-6140 no BFF e a TS-6137
  no front, onde vive o lote do dia.
- **A P7 (TS-6128)** segue em paralelo na cessão e no BFF, já com `liquidation-batches:run`; o
  diálogo dela nasce nesta tela (5.3).
- **Contrato antes dos agentes:** um arquivo com o JSON de exemplo das rotas novas do BFF, com os
  códigos de `stage`, `status` e `trigger`, o formato e o fuso de `next_send_at`, `day` nulo e os
  nomes dos parâmetros (`fund`, `products` e `date`, como em `resumo_diario.py:184-187`). O front
  trabalha com dados falsos a partir dele enquanto a cessão anda.
- O plano (`superpowers:writing-plans`) define os agentes: um por repositório.

## 10. Achados que viram proposta de card

- **Limpeza da virada**, depois de uma semana de produção: as rotas antigas da cessão (`/lotes/reais`,
  `/lotes/fake`, `GET /fake-batches` sem `somente_avulsos`) e do BFF (`GET /fake-batches`,
  `GET /real-batches`), as roles antigas no Azure, os monitores das rotas que saem e os workflows que
  as chamam. Antes de apagar, nenhum `/iam/actions` com o escopo antigo.
- **Contador de avulsos por job:** o número de pagamentos sem lote de qualquer data, calculado fora da
  requisição.
- **Monitores da tela nova:** p95 e tempo esgotado de `lotes-por-etapa` e da rota dos avulsos, e a
  duração do fechamento.
- **Fechamento sem dia:** com o interruptor desligado, o fechamento de uma chave começa lendo os ~1,03
  milhão de avulsos. Medir no Datadog.
- **DBA:** autovacuum e reindexação nas tabelas que a listagem lê.
- **"Envio atrasado" sem ação:** o lote `pendente` que o backstop desistiu de reenviar não tem botão
  na tela; hoje o reenvio dele é manual.
- O front manda o `identifier` no parâmetro `batch_id` de aprovar e recusar (o valor está certo, o
  nome não).
- Telas com 3 ou mais botões na linha: aplicar a regra do `⋯`.
- `/liquidar` não confere o estado do lote.
- O acúmulo antigo de lotes parados, a combinar com a operação (descartar, recusar ou reprocessar em
  lote). Réplica, 11/12, todos os fundos:
  - `conciliacao_manual`: 3.223 lotes com mais de 30 dias, de 3.239;
  - `errado`: 24.198 com mais de 30 dias, de 24.279;
  - os 27 mil vigentes abertos com lote vazio continuam fora (decisão de 08/12).

## 11. Em aberto

- **A visão de Pendências** (5.2 e 5.5.1): o alternador no lugar da aba, a janela de 30 dias com teto
  de 90 e os critérios que entram. Confirmar na aprovação deste documento.
- **Staging:** se a virada passa por lá antes da produção [H].

## 12. A revisão

Três revisores leram o desenho em 11/12, cada um num ângulo, e depois contestaram os relatórios uns
dos outros: 42 achados, dos quais 5 bloqueavam a subida (o aviso de avulsos sem data, a tela sem os
totais, a exclusão de um dia só no lote aberto, a remessa em vários fundos e o 403 depois da virada).
Este documento já traz as correções. Os relatórios, com a evidência de cada achado, estão na pasta
privada do projeto (`agents/tela-unica/debate/`, o resumo em `consolidado.md`).

## Consultas desta análise

Na réplica, só leitura, com `statement_timeout`, uma por vez; só agregados. Arquivos na máquina de
Pietro, fora do repo:
- `~/.cache/artemis-replica/conciliacao-fluxo-30d.sql`: entrada e saída da conciliação, por gatilho;
- `~/.cache/artemis-replica/conciliacao-manual-motivo-30d.sql`: os lotes da fila manual por gatilho e
  motivo, e os parados agora;
- `~/.cache/artemis-replica/lotes-que-pedem-acao-por-idade.sql`: os lotes em conciliação, `errado` e
  `rejeitado`, por idade;
- `~/.cache/artemis-replica/debate-a/`: as medições da revisão de desempenho (planos, tempos a frio e
  quente, contagens).
