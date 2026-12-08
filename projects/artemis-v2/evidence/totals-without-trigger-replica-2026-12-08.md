# Totais sem gatilho: soma pelo índice do lote e contratos apagados na réplica (08/12/2026)

**Conclusão:**
- Somar os pagamentos de um lote só pelo índice do lote, sem ir a parcela, contrato e processo do
  contrato (a cadeia do cadastro), custa ~6,6 µs por pagamento com o disco em parte frio. Com a
  cadeia, a medição de 26/11 deu ~680 µs por pagamento. É cerca de 100 vezes menos, mas ainda cresce
  com o lote.
- Escrita como join simples, a mesma soma faz o planejador varrer a tabela de pagamentos inteira: a
  estatística da coluna do lote estima ~102 mil pagamentos por lote, e a média medida é 119. Escrita
  lote a lote (`LATERAL`), ela usa o índice.
- Nenhum dos 98.608 processos de contrato apagados de 24/11 a 08/12 tem pagamento, em lote aberto,
  em lote fechado ou sem lote (a medição 4 olhou só os lotes de vigente aberto; a revisão da tarde
  refez sem esse recorte, abaixo). Procurar os apagados a partir do índice parcial custa de 43 a 53 s
  e não serve para tela.

Desenho que usa estes números: [04-hot-data-and-config-cache-design.md](../tasks/04-hot-data-and-config-cache-design.md).

## Medição

- **Fonte:** réplica de leitura de produção, em 08/12/2026; sessão só leitura, `statement_timeout`
  de 20 a 60 s, uma consulta por vez, `EXPLAIN (ANALYZE, BUFFERS)` salvo onde indicado.
- **SQL:** [totals-without-trigger-2026-12-08.sql](../attachments/sql/totals-without-trigger-2026-12-08.sql),
  na ordem da tabela.
- **Código de referência:** cessão `origin/master` 0dea9145c (07/12/2026).

| # | O que | Resultado |
|---|---|---|
| 1 | Soma de todos os vigentes abertos (`fechado = false`), lote a lote pelo índice `ix_liquidacao_pagamento_liquidacao_lote_id` | 23,2 s; 29.805 vigentes, média de 119 pagamentos (~3,5 milhões, quase todos dos 2.077 vigentes que apontam para lote já concluído); 472.742 páginas lidas do disco e 513.014 em cache, 23,4 s de I/O; ~6,6 µs por pagamento |
| 2 | A mesma soma como join simples | plano com varredura paralela da tabela inteira, estimando 263 milhões de linhas no join; o índice do lote estima 102.130 linhas por lote; executada, foi cancelada em 60 s |
| 3 | Os lotes abertos como a listagem de lotes fake os lista (vigente aberto e lote `pendente`) | 1,6 s; 27.729 vigentes, quase todos vazios no horário da medição (depois dos fechamentos por horário); 1,4 s de I/O na busca de cada lote pela chave; as páginas de pagamento já estavam em cache |
| 4 | Pagamentos de contrato apagado desde 24/11 nos lotes dos vigentes abertos, a partir do índice parcial `ix_contrato_processo_data_delete` | 53,4 s; 98.608 processos de contrato apagados (~7 mil por dia), 98.488 contratos, 399.376 parcelas, **0 pagamentos**; a busca do contrato pelo processo custou 0,86 ms cada (108,6 s de I/O somando os 2 processos paralelos) |
| 5 | A consulta 4 sem o filtro de data (só o plano) | o planejador estima ~1,47 milhão de processos apagados (612 mil por processo paralelo) e varre `contrato_parcela` inteira; não executada |

**Referência de 26/11** ([lotes fake](fake-listing-open-batches-replica-2026-11-26.md)): a soma do maior
lote aberto (73.559 pagamentos) com a cadeia levou 50,0 s com o cache frio, ~680 µs por pagamento.

**Leitura dos números:**
- A medição 1 é o teto: soma também lotes já concluídos. A 3 é a da tela, num horário de lotes
  abertos quase vazios; num dia cheio como 26/11 (243 lotes com 249.196 pagamentos), a taxa da
  medição 1 dá ~1,6 s com o disco frio **[H]**.
- Por extrapolação da taxa, um lote aberto de 1 milhão de pagamentos levaria ~7 s com o disco frio
  **[H]**.
- Os 27 mil vigentes vazios do 1109 (junho de 2026) custam ~1,4 s por abertura da tela, na busca do
  lote de cada um.

**Por que nenhum apagado tem pagamento [C]:**
- Só se apaga a versão anterior de um contrato quando ela está `rejeitado` ou `errado`
  (`ESTADOS_SUBSTITUIVEIS`, `cessao/database/models.py:4511`; `descartar_versao_anterior`,
  `cessao/receptores/base.py:120-150`).
- O pagamento só entra em lote com a cessão do contrato `cadastrado` e o contrato não apagado
  (`_eligible_payments_query`, `cessao/api/liquidacao/refact.py:676-697`;
  `FAKE_BATCH_REQUIRED_ASSIGNMENT_STATE`, `:215`).
- **[H]** se um processo `cadastrado` pode passar depois a `rejeitado` ou `errado`. Para validar,
  contar no log de estados do processo do contrato as passagens de `cadastrado` para esses estados.

## Revisão da 23a (08/12, à tarde)

Consultas da revisão adversarial do desenho, na mesma réplica, uma por vez, só leitura. O SQL está
na pasta privada do projeto, em `scripts/sql/20261208_revisao23a_*.sql`.

| O que | Resultado |
|---|---|
| Pagamento de contrato apagado em qualquer lugar (lote aberto, lote fechado ou sem lote), desde 01/12 | 0; 2,7 s |
| O mesmo desde 24/11 | 0; 43,3 s |
| Vigentes abertos pelo estado do lote | `concluido` 2.077 (920 nos últimos 6 meses, 85 nos últimos 30 dias, o mais novo de 24/11); `pendente` 27.733 |
| Exclusões de pagamento por lote desde 30/10 | até 7.762 num lote em 55 s (30/11) e 6.644 em 28 s (02/12) |
| Maiores lotes do produto 80 em 7 dias | 580.873 (lote 1852820), 493.550, 294.422, 235.136, 175.449, 167.215 e 112.601 pagamentos; no 80, cada pagamento é uma remessa |
| Plano da soma completa do lote 1852820 (só `EXPLAIN`) | junção aninhada, 4 buscas por índice por pagamento (parcela, contrato, processo do contrato e processo da liquidação) |
| `pg_stats` de `liquidacao_pagamento.liquidacao_lote_id` | `n_distinct` 7.637, `null_frac` 0,0017, correlação 0,985 |
| `pg_stats` de `contrato.sacado_id` e `liquidacao_pagamento.parcela_id` | `null_frac` 0 |

## Envios por produto (pergunta 21 do usuário, 08/12)

Cada chamada de `POST /operacao/liquidacao` cria um `proc_id` próprio, e cada pagamento tem um
processo de liquidação.

| # | O que | Resultado |
|---|---|---|
| 6 | Envios por produto, 7 dias, todos os produtos (consulta 5) | 50,1 s; não serve para tela |
| 7 | Amostra de um produto, até 1.000 processos de 7 dias (consulta 6) | 0,26 s no 80, 0,40 s no 1472 e no 845; parte do índice de data estava em cache pela consulta anterior; com o disco frio, poucos segundos **[H]** |

Envios com um pagamento só, 7 dias até 08/12/2026 (consulta 5):

| Produto | Envios | Envios de 1 pagamento | Pagamentos |
|---|---|---|---|
| 80 | 2.301.772 | 2.301.768 | 2.306.408 |
| 81 | 264.390 | 264.386 | 265.640 |
| 15 | 259.375 | 259.369 | 259.977 |
| 4 | 153.288 | 153.284 | 160.089 |
| 1109 | 37.231 | 37.231 | 37.231 |
| 713 | 30.295 | 30.295 | 30.295 |
| 581 | 26.216 | 26.213 | 26.240 |
| 1406 | 23.465 | 23.465 | 23.465 |
| 1373 | 14.895 | 14.895 | 14.895 |

Produtos por arquivo no mesmo período: 1901 (15 envios, 729.651 pagamentos), 1505 (20; 26.628),
1538 (12; 14.876), 1145 (7; 12.102), 1143 (6; 4.983), 1802 (6; 5.579), 1472 (7; 1.704), 1637 (7; 439).
Os demais, abaixo de 150 envios.
