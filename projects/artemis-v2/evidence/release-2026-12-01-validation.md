# Validação da release de 01/12/2026 em produção

Acompanhamento do que subiu em 01/12 na [GDM-378](../gmud-release-20261201.md): TS-6011 (trava
compartilhada na entrada do lote aberto), TS-5749 (baixa das parcelas zeradas) e TS-5748 (baixa
dos cancelamentos incompletos). Serve também de base para o desenho da solução definitiva da
esteira da liquidação.

- **Fontes:** Datadog (logs, `env:production`); réplica de produção (só leitura); código da
  cessão no commit `89afecbd3`, o que está em produção.
- **Consulta feita em:** 02/12/2026, ~11:45 de Brasília; atualizada às ~17:40 (zeradas e
  fechamentos da tarde) e às ~21:20 (descarte dos vazios do 1043 e fechamentos por horário).
  Horários em Brasília (UTC−3).
- **Atualizar:** depois do pedido de fechamento da linha `origem:*:1043:457:209` na tela.

## Versão em produção [C]

Cessão `prod-89afecb` (merge da `release/20261201` na `master`) nos dois ambientes,
`asgard-production` e `viva-production` (argocd `1fc220a`), com o rollout terminado por volta de
19:13 de 01/12. Antes: `prod-c6f88ce`.

## Migration [C]

- **Principal:** a réplica está em `alembic_version = 3c6d1e8f5a27` (02/12, ~11:50), a última
  migration da `master`. Consulta: `select version_num from alembic_version`.
- **Segundo ambiente (`viva`):** sem réplica. Indireto: os 11 agendamentos que existem lá são os 5
  das zeradas (`79a0e692d29b`) mais os 6 dos cancelamentos incompletos (`3c6d1e8f5a27`), que só
  insere esses agendamentos.

## TS-6011: entrada no lote aberto do produto 80 [C]

Evento `"Entrada no lote aberto da liquidação concluída"` (`cessao/api/liquidacao/refact.py:4378`),
filtro `@produto_id:80`, medidas `@duration_ms`, `@recuos_por_trava` e `@chaves_com_recuo`.

| Janela | Pagamentos | Mediana | p95 | Máximo | Recuos por trava | Chaves com recuo |
| --- | --- | --- | --- | --- | --- | --- |
| 02/12, 00:00 a 11:44 (com o hotfix) | 410.010 | 56 ms | 100 ms | 3.457 ms | 0 | 0 |
| 01/12, 00:00 a 11:44 (antes do hotfix) | 636.805 | 1.002 ms | 1.408 ms | 5.124 ms | 674 | 674 |

Chegada em 02/12, contagem em blocos de 10 minutos:

- primeira entrada no bloco das 08:00; 50% até o bloco das 09:10; 95% até o bloco das 10:30;
  último bloco com entradas, 10:40 a 10:50;
- pico de 63.822 entradas no bloco das 10:10 (~106 por segundo). Antes do hotfix a entrada ficava
  em ~70 por segundo, com os pagamentos do mesmo fundo e produto entrando um de cada vez;
- comparação: em 01/12, 95% só às 12:20; em 17/11, tudo até 10:45.

O volume de 02/12 até 11:44 é menor que o de 01/12 na mesma janela (410 mil contra 637 mil). A
mediana e o p95 são por pagamento, e o pico de 106 por segundo passou do teto de antes.

## Fechamentos depois do deploy [C]

Eventos `"Fechamento de lote fake concluído"` e `"Falha no fechamento de lote fake"`
(`cessao/api/liquidacao/refact.py:4008` e `:4002`), de 01/12 19:10 a 02/12 11:44:

- 11 fechamentos, todos `status=closed`, sem `reason`; o mais longo levou 16,4 s;
- 0 falhas. Nenhum esperou a trava até o `FAKE_BATCH_CLOSING_LOCK_TIMEOUT_MS` (30 s,
  `refact.py:121`); se esperasse, falharia com o motivo "em uso por outro processo"
  (`FAKE_BATCH_CLOSING_BUSY_REASON`, `refact.py:350`).

### 02/12, de 11:44 a 17:35 [C]

- 75 eventos "concluído": 73 `closed` (mediana de 0,7 s, máximo de 41,9 s, no produto 1901) e 2
  `failed` com o motivo de tempo limite (`FAKE_BATCH_CLOSING_TIMEOUT_REASON`, `refact.py:346`).
  Nenhum falhou por trava ocupada. O 15 e o 581 fecharam uma vez cada (23,4 s e 6,9 s).
- As 2 falhas são da mesma linha do produto 1043, `origem:*:1043:457:209`, pedidas às 12:57 e às
  13:06. Cada uma levou ~481 s, o `FAKE_BATCH_CLOSING_STATEMENT_TIMEOUT_MS` (480 s, `refact.py:120`):
  uma consulta passou do limite e o banco a cancelou, e o `QueryCanceled` vira o motivo de tempo
  limite (`refact.py:4067`). A outra linha do 1043 (`origem:*:1043:1282:209`) fechou em 0,7 s às
  12:57. Até 17:35, nenhum pedido novo da linha 457:209.
- Spans indexados das 12:55 às 13:16 (amostra que favorece os lentos): 2 consultas de 480 s no
  `postgres`, a contagem de pagamentos por lote (`SELECT liquidacao_pagamento.liquidacao_lote_id,
  count(...)`) com `NOT EXISTS` sobre parcela, contrato e processo. Na mesma janela, a tela:
  `GET /liquidacao/fake-batches` com 18 spans acima de 60 s (máximo de 360 s) e
  `GET /liquidacao/fake-batches/payments` com um de 782 s.
- **Causa da falha do 1043 [C]** (planos na réplica): a consulta é `contar_pagamentos_dos_lotes`
  (`refact.py:2528`), com o filtro de processo excluído que o listener acrescenta
  (`cessao/database/listeners.py:710`). A linha sem origem levava os 177 vigentes abertos da chave,
  176 deles vazios. Com 100 lotes ou mais na lista, o planejador troca o anti join por uma leitura
  inteira de `contrato_parcela` (834,6 milhões de linhas), porque a estatística de valores
  distintos de `liquidacao_pagamento.liquidacao_lote_id` (7.637) faz estimar ~53 mil pagamentos por
  lote (real: 0 a 15). Não é carga: CPU do primário com média de 14% das 12:55 às 13:16. O mesmo
  filtro escrito com `OFFSET 0` (barreira que impede a troca de plano) contou os 177 lotes em 82 ms.

### 02/12, de 17:35 a 21:15 [C]

- Nenhum evento "Fechamento de lote fake concluído" nem "Falha no fechamento de lote fake": de 11:44
  a 19:30 a contagem é a mesma de até 17:35 (73 `closed`, 2 `failed`), e depois das 19:30, zero.
- Fechamento por horário (`liquidacao.fechar_lotes_do_produto_por_horario`, réplica): produtos 4,
  15, 81, 581 e 1406 às 16:00, 17:00, 18:00 e 20:45; 1604 só às 16:00. Às 20:45, todos `sucesso`
  com 0 chaves e 0 lotes, mas com `duracao_ms` de ~245 s nos produtos 4, 15, 81 e 1406 e de 123 s no
  581. **[H]** a busca das chaves é lenta, ou há uma espera comum aos quatro (a duração quase igual
  sugere a espera); validar pelos spans da tarefa das 20:45.
- O agendamento do 1043 (13:30) está desligado: as linhas dele só fecham por pedido na tela.

## Descarte dos vazios da linha 1043:457:209 (02/12, 21:12) [C]

- **O quê:** os 176 lotes `pendente` sem pagamento e com vigente aberto da linha, cada um com uma
  origem própria (UUID), criados de 26/11 03:11 a 27/11 07:48 (UTC, como gravado), nenhum com rastro
  de envio (`liquidacao_lote_adm`, `liquidacao_lote_arquivo`, `liquidacao_saldo_comprometido`). A
  limpeza da TS-5596 deixa esse caso de fora (`cessao/api/liquidacao/lote_vazio.py:83-115`).
- **Como:** SQL avulso (guardado fora do repo), numa transação, com trava sem espera no lote e no
  vigente. Grava o mesmo que a limpeza e a função de descarte (`lote_vazio.py`,
  `cessao/scripts/limpar_lotes_sem_pagamento.py`, commit `89afecbd3`): vigente `fechado`, logs "Lote
  de liquidação fechado." e "Lote sem pagamento descartado." (`origem script_limpeza`) e lote
  `descartado`. Nada foi apagado. Antes, testado num Postgres descartável com o esquema desse commit,
  comparando o que o SQL grava com o que o código grava.
- **Conferência na réplica (21:15):** 176 `descartado`, todos com o vigente fechado, um log de cada
  tipo e nenhum pagamento; gravados às 00:12:37 UTC. A linha ficou com 1 lote `pendente` aberto (de
  02/12, com pagamentos) e 4 `concluido` de 25/11. Até 21:15, nenhum pedido de fechamento da linha.
- **Outros lotes `pendente` vazios com vigente aberto (réplica, 02/12), não tocados:** 1109 com
  27.399 (de 29/06/2026, linha 853:473) e grupos menores em 911, 944, 977, 1212, 1213, 1373, 1802 e
  1901. **[H]** um fechamento sem origem da linha do 1109 leva todos e cai na mesma troca de plano.
  Ficam como estão por ora (decisão de 03/12).
- **Origem dos 176 (réplica, 03/12) [C]:** todos nasceram pelo código, com o log de criação que o
  ORM grava (`autor` SISTEMA, estado `pendente`, `cessao/database/models.py:446`), e só esse log até
  o descarte; nenhum por INSERT direto. 160 deles foram criados na mesma hora, 26/11 das 10h às 11h
  (horário de Brasília), e os outros 16 espalhados de 26/11 00h a 27/11 04h. Cada vigente tem uma
  origem UUID. **[H]** foram gerados por ações manuais (um disparo pontual, não um defeito
  contínuo); por isso não virou item.
- **Linha em 03/12, 11:06 [C]:** o mesmo lote `pendente` aberto, criado em 02/12 às 00:20 (horário
  de Brasília), com 27 pagamentos; nenhum pedido de fechamento.
- **Consultas:** contagem por produto, chave e dia em `liquidacao_lote_processo` junto de
  `liquidacao_lote_vigente` (`fechado = false`), `estado_atual = 'pendente'`, sem pagamento; depois
  do descarte, a mesma junção da linha agrupada por estado e vigente, com a contagem dos logs de
  origem `script_limpeza`.

## Jobs de baixa de R$ 0 (TS-5748 e TS-5749)

- **Cancelamentos incompletos [C]:** ligados em 01/12, ~19:28, para os produtos 15 e 581. Dias
  rodados: 15 de 24/11 a 01/12 e 581 em 30/11 e 01/12, todos `sucesso`, com `total=0` e
  `contratos=0` (`contratos` conta contratos com parcela aberta,
  `cessao/api/liquidacao/cancelamentos_incompletos.py:137`). Em 02/12, às 15:30, `sucesso` nos
  dois, com `total=0` e `contratos=0`.
- **Parcelas zeradas [C]:** ligadas para 15 e 581. A primeira rodada, em 02/12 às 15:30, falhou nos
  dois: a consulta das parcelas na réplica passou do limite de 2 min
  (`TIMEOUT_CONSULTA_PARCELAS_ZERADAS_MS`, `cessao/api/liquidacao/parcelas_zeradas.py:37`) e foi
  cancelada (`QueryCanceled`), das 15:30:01 às 15:32:01. Nada foi publicado: não há o evento "Baixa
  de parcelas zeradas publicada" (`parcelas_zeradas.py:131`). O limite é constante no código, sem
  variável de ambiente.
- **Causa das zeradas [C]** (planos na réplica): a consulta (`parcelas_zeradas.py:44`) lê todas as
  parcelas das cessões cadastradas do produto, 850.673 cessões no 15 e 78.298 no 581, a ~1,9 ms por
  cessão com o disco frio. Nenhum índice evita isso, porque o que decide se a parcela está zerada
  (`fechada`, `valor_aberto`, `valor_nominal`) está na própria parcela. Uma busca só do que mudou
  desde a rodada anterior (parcelas pagas em lotes enviados e cessões criadas no período) levou
  37,7 s no 15 e 11,4 s no 581; muda a regra e depende de decisão (item 28).
- **Rodada das 03:00 de 03/12 [C]:** com o novo horário, falhou nos dois do mesmo jeito, das
  03:00:01 às 03:02:01 (`QueryCanceled`). Decisão de 03/12: as zeradas ficam ligadas e a correção
  pela janela sobe num hotfix no mesmo dia (item 28).
- **Consulta das rodadas:** na réplica, `agendamento` junto de `agendamento_execucao` (pelo
  `agendamento_id`), filtro pela `tarefa` e pelo dia de `previsto_para`; colunas `status`,
  `iniciado_em`, `finalizado_em`, `resultado` e `erro`.
- Produtos 4, 80, 81 e 1406 desligados até saírem da VM de automações; no segundo ambiente, nada
  ligado.

## Pendentes

1. Zeradas do 15 e do 581: hotfix da janela em 03/12 (item 28), depois a rodada manual do acumulado
   e a conferência da rodada agendada seguinte.
2. Linha `origem:*:1043:457:209`: vazios descartados às 21:12 de 02/12; falta o pedido de
   fechamento na tela e conferir que fecha com 1 lote. A contagem do fechamento é o item 29.
3. Fechamento por horário das 20:45: ~245 s para achar 0 chaves; vai para a frente de performance,
   com a lentidão da tela de lotes fake (mensagem escrita em 03/12).

## Como medir de novo

Datadog, `v2.LogsApi.aggregateLogs`, `env:production`:

- entrada: query `"Entrada no lote aberto da liquidação concluída" @produto_id:80`, computes
  `count`, `median` e `pc95` de `@duration_ms`, `sum` de `@recuos_por_trava`; para a chegada,
  `count` com `type: timeseries` e `interval: 10m`;
- fechamentos: query `"Fechamento de lote fake concluído"`, agrupar por `@status` e `@reason`
  (`missing: none`), `max` de `@duration_ms`; falhas: `"Falha no fechamento de lote fake"`.

## Pagamentos sem lote e capacidade (02/12, ~15:00) [C]

- **Sem lote, na réplica:** pagamentos criados desde 01/12 00:00 UTC (30/11, 21:00 em Brasília) com
  `liquidacao_lote_id` nulo: 41, todos de 02/12 entre 08:14 e 08:15, produtos 4 (33) e 1406 (8), com a
  liquidação em `cadastrado`. Nenhum pagamento de 01/12 está sem lote, inclusive as ~52,4 mil linhas
  reenviadas pela Autocorreção à tarde (B35) e os 739 recuos de 01/12. Consulta: `liquidacao_pagamento`
  junto de `liquidacao_processo` (pelo uuid), `liquidacao_lote_id is null and data_criacao >=
  '2026-12-01'`, contagem por dia, produto e estado; usa o índice parcial de `data_criacao` dos
  pagamentos sem lote.
- **Sem lote, no Datadog:** evento "Pagamento de liquidação ficou sem lote aberto". 01/12 até o deploy:
  739 (80: 674; 4: 30; 15: 22; 1637: 13). Do deploy até 02/12 às 08:00: 0. 02/12: 41 (4: 33; 1406: 8),
  todos `OperationalError` por trava (`@recuos_por_trava` igual à contagem). **[H]** algo segurou a
  linha do vigente dessas chaves por mais de 2 s às 08:14; o próximo fechamento da chave leva esses
  avulsos, como levou os de 01/12.
- **"Erro na esteira" em 02/12:** 6, nenhum da máquina de estados da liquidação
  (`estados_desembolso.py`: 3; `estados_cessao.py`: 2; `estados_baixa.py`: 1).
- **Tempo de worker por pagamento:** spans `celery.run` indexados (amostra que favorece os lentos), 02/12
  das 09:30 às 10:50: `esteira_liquidacao` com mediana de 243 ms, média de 285 ms e p95 de 453 ms;
  `persistir_payload_liquidacao` com mediana de 91 ms e média de 104 ms. São ~0,39 s de worker por
  pagamento: com 4 réplicas de 16 processos, o teto dos workers fica em ~165 pagamentos por segundo.
- **CPU do banco principal da cessão** (`aws.rds.cpuutilization`, média de 30 min): 02/12, 83% das
  10:00 às 10:30, com ponto máximo de 99%; 01/12, 98% das 11:00 às 11:30. Até 834 commits por segundo
  no pico de 02/12. A réplica ficou abaixo de 35% na média de 30 min. **[H]** a esteira é a maior parte
  dessa carga: o pico da CPU coincide com o pico da chegada.
