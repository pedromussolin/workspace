+++
type = "bug"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 29 — Contagem do fechamento de lote fake com OFFSET 0

## Contexto

Para a próxima sprint. Ao fechar uma linha de lote fake, `_close_fake_batch`
(`cessao/api/liquidacao/refact.py:4135`) conta os pagamentos dos lotes com
`contar_pagamentos_dos_lotes` (`refact.py:2527-2542`), depois de fechar os vigentes da linha. O
listener de soft delete (`cessao/database/listeners.py:710-728`) acrescenta à contagem um
`NOT EXISTS` sobre parcela, contrato e processo. Com 100 lotes ou mais na lista, o planejador troca o
anti join por uma leitura inteira de `contrato_parcela` (834 milhões de linhas): a estatística de
valores distintos de `liquidacao_pagamento.liquidacao_lote_id` (7.637) faz estimar ~53 mil pagamentos
por lote, contra 0 a 15 reais. A contagem passa do `statement_timeout` de 480 s (`refact.py:120`), o
fechamento falha e os vigentes da linha ficam travados nesse tempo.

Corrigir o `n_distinct` dessa coluna na base também evita a troca de plano, sem deploy; a mudança no
código protege contra a próxima estatística ruim.

## Desenho combinado

Na contagem, escrever o mesmo filtro de soft delete à mão, com `OFFSET 0` na subconsulta (o
SQLAlchemy 1.3 gera `LIMIT ALL OFFSET 0`), no lugar do filtro do listener. O `OFFSET 0` é uma barreira
de otimização: o Postgres não converte o `EXISTS` em anti join e mantém a busca por lote. O total
contado não muda (o que o lote leva, sem pagamento de contrato descartado). Mudar o listener para
todas as queries fica fora: é mudança de arquitetura.

## Pronto quando

- Teste que compila a contagem e confere o `OFFSET 0` no `NOT EXISTS`, e que o total segue sem os
  pagamentos de contrato descartado.
- `EXPLAIN` na réplica da contagem com uma lista de 177 lotes abaixo de 1 s.
- Suíte da cessão verde nos dois modos (local e da CI).

## Como reproduzir

Na réplica, `EXPLAIN` da contagem atual com uma lista de 100 lotes ou mais: o plano lê
`contrato_parcela` inteira (`Parallel Seq Scan`). Em produção, pedir o fechamento de uma linha com 100
lotes abertos ou mais.

## Evidência

- 02/12, das 12:55 às 13:16: o fechamento da linha `origem:*:1043:457:209` (177 lotes abertos, 176
  vazios) falhou duas vezes; no Datadog, dois spans da contagem de 480 s, cancelados pelo
  `statement_timeout`.
- Na réplica, a mesma contagem com `OFFSET 0` contou os 177 lotes em 82 ms a frio; um lote de 6.505
  pagamentos levou 12,2 s a frio, o mesmo custo do plano de hoje para um lote só.
