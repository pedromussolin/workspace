# Validação da release de 01/12/2026 em produção

Acompanhamento do que subiu em 01/12 na [GDM-378](../gmud-release-20261201.md): TS-6011 (trava
compartilhada na entrada do lote aberto), TS-5749 (baixa das parcelas zeradas) e TS-5748 (baixa
dos cancelamentos incompletos). Serve também de base para o desenho da solução definitiva da
esteira da liquidação.

- **Fontes:** Datadog (logs, `env:production`); réplica de produção (só leitura); código da
  cessão no commit `89afecbd3`, o que está em produção.
- **Consulta feita em:** 02/12/2026, ~11:45 de Brasília; atualizada às ~17:40 (zeradas e
  fechamentos da tarde). Horários em Brasília (UTC−3).
- **Atualizar:** depois do fechamento das 20:45 de 02/12.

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
  count(...)`) com `NOT EXISTS` sobre parcela, contrato e processo; o trecho do código ainda não foi
  localizado. Na mesma janela, a tela: `GET /liquidacao/fake-batches` com 18 spans acima de 60 s
  (máximo de 360 s) e `GET /liquidacao/fake-batches/payments` com um de 782 s. **[H]** carga no
  banco ou plano ruim nessas consultas; falta o plano (`EXPLAIN`) na réplica.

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
  variável de ambiente. **[H]** a consulta percorre as parcelas não fechadas de todas as cessões
  cadastradas do produto, com a subconsulta do pago em lote enviado por parcela
  (`parcelas_zeradas.py:44`); falta o plano na réplica.
- **Consulta das rodadas:** na réplica, `agendamento` junto de `agendamento_execucao` (pelo
  `agendamento_id`), filtro pela `tarefa` e pelo dia de `previsto_para`; colunas `status`,
  `iniciado_em`, `finalizado_em`, `resultado` e `erro`.
- Produtos 4, 80, 81 e 1406 desligados até saírem da VM de automações; no segundo ambiente, nada
  ligado.

## Pendentes

1. Zeradas do 15 e do 581: sem mudança, a rodada de 03/12 às 15:30 falha do mesmo jeito.
2. Linha `origem:*:1043:457:209`: sem fechar desde as 13:06 de 02/12; descobrir qual consulta passou
   de 480 s.
3. Fechamentos de 02/12 até as 20:45: status, `reason` e duração.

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
