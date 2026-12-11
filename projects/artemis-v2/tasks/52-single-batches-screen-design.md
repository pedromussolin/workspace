# Tela única de lotes de liquidação, por etapa

Desenho de 11/12/2026, em revisão. Substitui as abas "Fechamento de Lotes" e "Conciliação manual" da
página `/liquidation-batches` por uma listagem só, em que cada lote aparece pela etapa em que está.
Card: a criar nesta sprint (seção 9). Linhas de código valem contra: cessão `d2547fdc8` (branch da
TS-6132), BFF `cacc437` (TS-6130), front `4b11a305` (TS-6127).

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
- Mudar regra de fechamento, conciliação ou esteira. A tela chama as mesmas rotas de ação de hoje.
- Apagar as rotas antigas da cessão (`/lotes/reais`, `/lotes/fake`, `GET /fake-batches`): isso vira
  card depois da virada.
- Corrigir os achados da seção 10, que viram propostas de card.

**Seria fracasso mesmo funcionando**
- Alguém perder acesso na virada da permissão.
- A tela ficar mais lenta que a aba "Conciliação manual" no fundo grande com um dia.
- "Excluir" com dois sentidos na mesma tela, como hoje.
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
- **`pendente` com o vigente já fechado** existe. Aparece entre o commit do fechamento e a esteira,
  quando o envio falha (o backstop pega depois de 15 min e até 7 dias, `refact.py:500-502`), na volta
  da conciliação aprovada e no reenvio.
- **Estados do lote** (`cessao/states/liquidacao.py:43-102`, 15 valores, coluna de texto livre):
  `pendente`, `aguarda_conciliacao`, `conciliacao_auto`, `conciliacao_manual`, `liquidando`,
  `liquidado`, `baixando_registro`, `registro_baixado`, `cobranca_baixada`, `callback`, `liberado`,
  `concluido`, `rejeitado`, `errado` e `descartado`.
- **As ações e as chaves de cada uma:**
  - fechar e excluir usam a `chave`;
  - aprovar e recusar a conciliação (`/conciliacao/revisao/<uuid>/...`) e reenviar (`/reenviar`) usam o
    uuid do lote (`identificador`);
  - rejeitados (`/pagamentos/rejeitados`) usam o `id` inteiro.
- **A exclusão de uma linha** apaga os pagamentos pendentes da linha, inclusive os do lote aberto
  dela (`_motivo_para_pular_liquidacao`, `refact.py:5314-5330`).
- **`motivo_conciliacao`** existe no lote (`models.py:5944`), com o texto de tela em
  `api/liquidacao/descricao_conciliacao.py`. Nenhuma das duas listagens o devolve.
- **Permissões no BFF** (`src/shared/utils/permissions.py:262-285`):
  - `liquidation-fake-batches`: `read`, `delete`, `run`;
  - `liquidation-real-batches`: `read`, `reprocess`, `approve`.

  A regra do BFF (`.ai/rules/permissions.md`, D129): página de uma área usa o próprio prefixo como
  escopo. A troca de escopo tem roteiro próprio (5.6).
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

| Etapa | Estados | Observação |
|---|---|---|
| Aberto | `pendente` com vigente aberto | ignora o filtro de data (5.2) |
| Em conciliação | `aguarda_conciliacao`, `conciliacao_auto`, `conciliacao_manual` | linha mostra o motivo |
| Em liquidação | `pendente` com vigente fechado, `liquidando`, `liquidado`, `baixando_registro`, `registro_baixado`, `cobranca_baixada`, `callback`, `liberado` | |
| Concluído | `concluido` | |
| Com problema | `errado`, `rejeitado` | |
| (fora da tela) | `descartado` | não tem pagamento, e a listagem exige pagamento do fundo |

[minha decisão] A etapa que a proposta anterior chamava "Enviado à administradora" passa a se chamar
"Em liquidação". Ela também guarda o `pendente` com o vigente fechado, que ainda não foi à
administradora: ou está na fila da esteira (segundos) ou perdeu o envio, e aí o backstop o reenvia
depois de 15 min. A pílula da linha mostra o estado fino, e esse caso aparece como "Na fila de envio".
Num fundo com conciliação, esse lote passa por "Em liquidação" por segundos antes de ir para "Em
conciliação". Aceito: a etapa é a do momento.

A etapa é calculada na cessão, num `CASE` no SQL, para que filtro, contagem e ordenação saiam do
banco. O BFF só repassa a etapa e o rótulo.

### 5.2 A listagem na cessão

Uma rota nova no `refact.py` (diretriz do projeto: código novo da liquidação vai lá, em rota própria):
`GET /liquidacao/lotes-por-etapa`, com `@consulta_replica`. Ela reaproveita a consulta da L1
(`RepositoryLiquidacao.get_lotes`), com o filtro do lote aberto atrás de um parâmetro, como aprovado
na abordagem B.

**Parâmetros:** `fundo_id` (obrigatório), `produto_id[]`, `data_inicio` e `data_fim` (obrigatórios,
valem só para os lotes fechados), `etapa[]`, `page`, `per_page` (1 a 200) e `sort`.

**As duas pernas:**
- *Abertos:* vigentes com `fechado = false` do fundo (`vigente.fundo_id`, sem a cadeia
  parcela/contrato), em qualquer data, juntados ao lote `pendente`. Como em
  `_lotes_abertos_da_listagem_de_lotes_fake`, só entra lote com pelo menos um pagamento. Quantidade e
  valor vêm pelo LATERAL no índice do lote, porque o lote aberto não tem total guardado
  (`totais/calculo.py:129`).
- *Fechados:* a L1 de hoje, com a janela de datas, o pertencimento ao fundo
  (`_real_batch_belongs_to_fund`) e os totais da TS-6135. O critério de fechado é o mesmo da L1: tudo
  que não é o aberto.

A perna dos abertos não passa pela janela de datas. Um lote aberto nascido há dias continua sendo o
que ainda não saiu, e é isso que o operador precisa ver. Todos os fechados seguem a janela, inclusive
os em conciliação e os com problema (Pietro, 11/12, opção (b): "como a aba de hoje").

**Visão de pendências:** com `pendencias=true`, a janela de datas não vale, e a perna dos fechados
traz só os lotes que esperam alguém: `aguarda_conciliacao`, `conciliacao_auto`,
`conciliacao_manual` e `errado`. Entram os nascidos desde `pendencias_desde`, que por padrão é 30
dias antes de hoje. A perna dos abertos não entra nessa visão, que já tem a sua etapa na visão por
data. A contagem por etapa segue a visão.

**Campos de cada linha:** os da L1 (`lote_id`, `liquidacao_id`, `lotes_da_remessa`, `fundo_id`,
`fundo_nome`, `produto_id`, `produto_nome`, `valor_pago`, `qtd_registros`, `estado_atual`,
`data_criacao`, `data_atualizacao`, `proc_id`, `proc_ids`), mais:
- `etapa`;
- `motivo_conciliacao`, com o texto de `descricao_conciliacao.py`;
- `conciliacao`, o modo do par produto e fundo: `nao_aplica`, `automatica` ou `manual`. Decide o nome
  do botão Enviar;
- só no lote aberto:
  - `chave`, com o dia, como `texto_da_chave_do_vigente`, `refact.py:962`;
  - `dia`, de `vigente.dia`;
  - `gatilho`;
  - `proximo_envio`: a `proxima_execucao_em` do agendamento do produto (`cessao/agendamento/`, a
    mesma que o agendador usa; `fechamento_por_horario.py:190` já a devolve na configuração); nulo
    nos outros gatilhos e com o agendamento desligado. É informativo: a tela não calcula horário.

A resposta traz também `contagem_por_etapa`, com as cinco etapas, contadas sobre os mesmos filtros
menos o de etapa. Assim os números do topo não mudam quando o operador troca de etapa.

**Ordenação padrão** [minha decisão]: pela ordem das etapas (Aberto, Em conciliação, Com problema, Em
liquidação, Concluído), depois `data_criacao` desc, com desempate pelo `identificador`. O que pede
ação vem primeiro. Os outros campos ordenáveis são os da L1.

**Chave `proc:`:** uma remessa pode ter vários vigentes abertos, um por produto, fundo e originador.
Aqui eles viram várias linhas, uma por lote; enviar qualquer uma fecha a remessa inteira. O diálogo diz
isso com a contagem de `lotes_da_remessa`.

**Custo:**
- A perna dos abertos é pequena e vai pelo índice do vigente.
- A dos fechados é a L1, com a janela de um dia.
- A contagem por etapa é um `count(*) FILTER` por etapa sobre as duas pernas antes do LIMIT, no lugar
  do `count() OVER ()`. Ela não pode ler pagamento: conta só lotes.
- **Medir** na réplica, no fundo grande e com um dia, contra a L1 de hoje, antes de ligar no front
  (seção 2: não pode ficar mais lenta que a aba de hoje).

### 5.3 Pagamentos sem lote

Os avulsos (pagamentos com `liquidacao_lote_id` nulo) não são lote, então ficam fora da tabela. Acima
dela, um aviso: "N pagamentos sem lote neste fundo", com o botão "Ver".

- **Na cessão:** `GET /liquidacao/fake-batches` ganha `somente_avulsos=true`, que desliga a perna do
  lote aberto. A resposta ganha `total_pagamentos`, a soma de `qtd_registros` sobre todas as linhas,
  calculada antes do LIMIT, como o `total_count`. O aviso consulta sem datas, porque um avulso de
  qualquer dia conta.
- **No front:** "Ver" abre um modal com a listagem de hoje, linha por chave, com as ações de hoje
  ("Enviar", que é o fechamento pela chave e cria o lote, e "Excluir pagamentos") e o mesmo
  acompanhamento de "Fechando…".
- **Avulso cuja chave tem lote aberto** [minha decisão]: o fechamento e a exclusão agem sobre a chave
  inteira, então "Enviar" ou "Excluir" nessa linha do modal levaria junto o lote aberto. Por isso a
  linha aparece no modal sem ações, com o texto "Vão junto com o lote aberto desta chave". A cessão
  marca a linha com `tem_lote_aberto`, um EXISTS do vigente aberto da mesma chave.
- **"Enviar" no lote aberto** é o fechamento de hoje pela chave com o dia [C]: fecha o lote e leva os
  avulsos aptos da mesma chave e do mesmo dia. O diálogo diz isso e mostra a soma dos dois.
- **"Trazer pagamentos de dias anteriores"** é a marcação da P9 e da P7 (desenho 30, 4.10). O padrão é
  "um lote por dia" (P7), e "tudo no lote da linha" (P9, `avulsos_desde` no fechamento) é a opção.
  - O backend da P9 já existe.
  - O da P7 (prévia, pedido e job) não começou: é a TS-6128.
  - [minha decisão] O item do `⋯` entra com o front da P7, nesta tela, e não na primeira entrega deste
    card. Sem a P7, o diálogo ficaria sem o padrão que o Pietro decidiu.

### 5.4 BFF

- **Permissão:** sai a 5.6.
- **Rota nova:** `GET /operations/liquidation/batches`, com `liquidation-batches:read`. Repassa os
  filtros (com `view=pending` e `since`, que viram `pendencias` e `pendencias_desde`), resolve os produtos do parceiro (`scope.resolve_assignment_products`, como as listagens de
  hoje) e devolve as linhas com `stage` e `stage_label`, `status` e `status_label` (um mapa único dos
  15 estados), `conciliation_reason` e `conciliation_reason_text`, `conciliation_mode`, `key`, `day`,
  `trigger`, `next_send_at`, e `stage_counts`.
- **Rota nova:** `GET /operations/liquidation/standalone-payments`, com `liquidation-batches:read`, que
  chama `/fake-batches?somente_avulsos=true` e devolve as linhas de hoje mais `total_payments`.
- **Rotas de ação:** ficam onde estão (`fake-batches/close`, `close/status`,
  `close/standalone-payments`, `DELETE /batches`, `real-batches/approve`, `refuse`, `reprocess`, `cnab`,
  `balance`, `payments`, `payments/rejected/export`). Passam a pedir `liquidation-batches:<ação>`. O
  `payments_reader` (`viewer.py:71-85`) vira só `liquidation-batches:read`.
- **Sai do BFF:** `GET /fake-batches` e `GET /real-batches` (o front não usa mais) e o stub
  `GET /fake-batches/export`.

### 5.5 Front

#### 5.5.1 A página

Rota e título ficam: `/liquidation-batches`, "Lotes de Liquidação". Saem o seletor de abas e os
componentes `close-batches` e `manual-reconciliation`. Os pedaços que servem vão para a feature: o
detalhe do lote (`batch-detail`), as tabelas de pagamentos, o `review-dialog`, o download do CNAB e o
acompanhamento do fechamento.

```
Lotes de Liquidação
[Fundo ▾]  [Produtos ▾]  ( Por data | Pendências )  [Data do lote: 11/12/2026 ▾]

Todas 48   Aberto 6   Em conciliação 3   Com problema 1   Em liquidação 21   Concluído 17

(!) 214 pagamentos sem lote neste fundo.                                             [Ver]

Lote        Data         Produto  Pagtos  Valor         Etapa
4c1e…       Dia 11/12    Prod A     120   R$ 85.000,00  Aberto · sai hoje às 16:00     [Enviar] [⋯]
9a07…       11/12 09:12  Prod B      44   R$ 30.100,00  Em conciliação                 [Aprovar] [Recusar]
                                                         Chegou depois do horário de corte
77d2…       10/12 17:40  Prod A      12   R$  4.210,00  Com problema · Errado          [Reprocessar]
1f9b…       11/12 08:01  Prod C      80   R$ 52.300,00  Em liquidação · Liquidando
```

- **Filtros:**
  - fundo, obrigatório como hoje;
  - produtos;
  - visão, "Por data" (padrão) ou "Pendências". É a "outra aba só com esses em estado transitório"
    que o Pietro propôs em 11/12. Vira um alternador e não uma aba, porque no BFF cada aba tem uma
    permissão própria (D129), e a página ficaria com duas de novo. Em "Pendências", o seletor de data
    dá lugar a "Desde DD/MM" (padrão: 30 dias), e a tabela mostra os lotes em conciliação e os
    `errado`, do mais antigo para o mais novo;
  - data, com o rótulo "Data do lote" e a dica "Lotes abertos aparecem em qualquer data";
  - etapa, num grupo de botões com a contagem de cada uma. "Todas" é o padrão [minha decisão].
- **Etapas em destaque:** "Em conciliação" com número maior que zero usa o tom de atenção; "Com
  problema", o de perigo.
- **Sai o filtro de status fino** [minha decisão]: a etapa o substitui, e a pílula mostra o estado.
- **URL:** `fund`, `products`, `view`, `date` (ou `since`, em Pendências), `stage`, `sort`, `page` e
  `detail` (o `identifier` da linha aberta). O `tab` sai; um link antigo com `tab` abre a página sem erro.

#### 5.5.2 A linha

- **Lote:** o começo do `identifier`, com o selo de remessa partida de hoje.
- **Data:** no lote aberto, o selo "Dia DD/MM" quando há `day`; nos outros, a `data_criacao`.
- **Produto, Pagamentos e Valor.**
- **Etapa:** a pílula da etapa com o estado fino ao lado ("Em liquidação · Liquidando").
- **No lote aberto, quando sai:**
  - manual: "Envio manual";
  - agendado: "sai hoje às HH:MM" ou "sai DD/MM às HH:MM";
  - automático: "sai quando a remessa completar".
- **Em conciliação:** o texto do motivo numa segunda linha.
- **Fechando ou excluindo:** a linha mostra "Fechando…", "Excluindo…" ou "Falha ao fechar", com o
  acompanhamento de hoje (`close/status` pelas chaves das linhas abertas da página).
- **Coluna Fundo:** sai, porque o filtro já fixa o fundo.
- **Cores:** o mapa de estados vira um só, e os estados que hoje caem no neutro ganham cor pela etapa.

#### 5.5.3 As ações por etapa

| Etapa e estado | Botão | No `⋯` |
|---|---|---|
| Aberto | "Enviar à administradora" (sem conciliação) ou "Enviar para conciliação" (com) | "Trazer pagamentos de dias anteriores"; "Excluir pagamentos" |
| `aguarda_conciliacao` | "Aprovar" (antes do corte, como hoje: `aprovar_antes_do_corte`) | |
| `conciliacao_auto` | (a rotina do corte está avaliando: sem ação) | |
| `conciliacao_manual` | "Aprovar" | "Recusar conciliação" |
| `errado` | "Reprocessar" | |
| demais | | |

- **Enviar:** chama `fake-batches/close` com a `chave`, como o "Fechar" de hoje. A confirmação diz o
  que acontece pelo modo de conciliação: vai à administradora; ou entra na conciliação automática
  antes do corte; ou espera aprovação na tela.
- **Excluir pagamentos:** o "Excluir" da aba Fechamento, com motivo. O diálogo diz que apaga os
  pagamentos pendentes da linha, inclusive os do lote.
- **Recusar conciliação:** o "Excluir lote" da aba Conciliação. Muda de nome porque recusa e mantém
  os registros.
- **Aprovar e Reprocessar:** como hoje.

Tudo que hoje está no detalhe continua no detalhe: CNAB, ver os lotes da remessa, exportar
rejeitados, saldo e métricas.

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
por `lote_id`, métricas e CNAB. O painel de saldo ("Conciliação financeira") aparece só em "Em
conciliação". No lote aberto, os pagamentos vêm pelo `lote_id`, porque o lote aberto é um lote real.

#### 5.5.6 Estados da tela

Carregando, vazio ("Nenhum lote nesta etapa.", com a dica de trocar a data quando a etapa não é
Aberto), erro, sem acesso (uma permissão só) e sem ações (sem `run`/`delete`/`approve`/`reprocess`
somem os botões; a leitura continua).

### 5.6 A permissão nova e a virada

- **Catálogo:** `liquidation-batches`, "Lotes de Liquidação", com as ações `read` (lista, pagamentos,
  saldo, extrato, CNAB e exportar), `run` (enviar e trazer pagamentos de dias anteriores), `delete`
  (excluir pagamentos), `approve` (aprovar ou recusar a conciliação) e `reprocess`.
- **Saem do catálogo** `liquidation-fake-batches` e `liquidation-real-batches`.
  `FRONTEND_ROUTE_PERMISSIONS` da página passa a pedir só o escopo novo.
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
- **Virada** (`.ai/rules/permissions.md` do BFF, "Troca de escopo ou de ação"):
  1. No deploy de cada ambiente, antes de BFF e front subirem, o Pietro cria as roles novas no Azure e
     as dá, de preferência pelos grupos de página ("Eu crio durante o deploy", 11/12). O roteiro do
     deploy traz a lista e a correspondência prontas.
  2. BFF e front sobem juntos.
  3. Depois do deploy, as roles antigas são apagadas pelo Controle de acesso.
  4. A GMUD lista as roles a criar e a correspondência.

### 5.7 Ordem de deploy

1. **Cessão:** rota nova e parâmetro `somente_avulsos`. São aditivos; o front de hoje não muda.
2. **Roles no Azure** do ambiente.
3. **BFF e front juntos.**

Na sandbox, entra na próxima release depois da 20261214, ou nela se ainda não estiver publicada.

## 6. Testes

- **Cessão:**
  - a etapa de cada um dos 15 estados, e o `pendente` com e sem vigente aberto;
  - o lote aberto de outro dia aparece com qualquer janela; o fechado, só na janela;
  - a contagem por etapa ignora o filtro de etapa;
  - nos campos do lote aberto, a `chave` com e sem dia e a remessa com vários vigentes;
  - `conciliacao` nos três modos;
  - `proximo_envio` no agendado;
  - a visão de pendências: sem janela, só os quatro estados, desde `pendencias_desde`, sem a perna dos
    abertos;
  - `somente_avulsos`, `total_pagamentos` e `tem_lote_aberto`;
  - o parceiro só vê os próprios produtos (pelo BFF);
  - medição na réplica (5.2).
- **BFF:**
  - as rotas novas e o mapeamento de etapa e estado;
  - toda rota do módulo pede `liquidation-batches:<ação>` e recusa as roles antigas;
  - o catálogo e o `FRONTEND_ROUTE_PERMISSIONS`.
- **Front:**
  - as ações por etapa e estado, a regra do `⋯` e o filtro de etapa com as contagens;
  - o aviso de avulsos e o modal;
  - o acompanhamento de "Fechando…";
  - os estados da 5.5.6;
  - o link antigo com `tab`;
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
  hoje (opção (b)). Os parados ficam numa visão à parte, a de pendências (5.5.1).
- Roles no Azure: "Eu crio durante o deploy".

## 8. O que fica para quem constrói

- A forma do SQL das duas pernas (UNION ALL ou CTE), desde que o custo da 5.2 se confirme.
- Os nomes internos das funções e dos schemas.
- A redação final dos diálogos, a partir dos textos de hoje, e a revisão de tela.
- Como o front reaproveita `batch-detail` e o acompanhamento do fechamento.

## 9. Card e ordem

- Card novo nesta sprint, criado pelo `/card`: "Tela única de lotes de liquidação por etapa", com
  cessão, BFF e front.
- A P7 (TS-6128) segue em paralelo na cessão e no BFF; o diálogo dela nasce nesta tela (5.3).
- O plano (`superpowers:writing-plans`) define os agentes: um por repositório, com o contrato do BFF
  (5.4) fixado antes, para o front trabalhar com dados falsos enquanto a cessão anda.

## 10. Achados que viram proposta de card

- O front manda o `identifier` no parâmetro `batch_id` de aprovar e recusar (o valor está certo, o
  nome não).
- As rotas antigas da cessão (`/lotes/reais`, `/lotes/fake`, `GET /fake-batches` sem
  `somente_avulsos`) e os escopos antigos no Azure: remover depois da virada.
- Telas com 3 ou mais botões na linha: aplicar a regra do `⋯`.
- `/reenviar` e `/liquidar` não conferem o estado do lote.
- O acúmulo antigo de lotes parados. Réplica, 11/12, todos os fundos:
  - `conciliacao_manual`: 3.223 lotes com mais de 30 dias, de 3.239;
  - `errado`: 24.198 com mais de 30 dias, de 24.279.

  Combinar com a operação o que fazer com eles (descartar, recusar ou reprocessar em lote).

## 11. Em aberto

- **A visão de pendências** (5.2 e 5.5.1) foi proposta em 11/12 a partir da ideia do Pietro, com o
  alternador no lugar da aba, a janela de 30 dias e os estados que entram. Confirmar na aprovação
  deste documento.

## Consultas desta análise

Na réplica, só leitura, com `statement_timeout`, uma por vez; só agregados. Arquivos na máquina de
Pietro, fora do repo:
- `~/.cache/artemis-replica/conciliacao-fluxo-30d.sql`: entrada e saída da conciliação, por gatilho;
- `~/.cache/artemis-replica/conciliacao-manual-motivo-30d.sql`: os lotes da fila manual por gatilho e
  motivo, e os parados agora.
- `~/.cache/artemis-replica/lotes-que-pedem-acao-por-idade.sql`: os lotes em conciliação, `errado` e
  `rejeitado`, por idade.
