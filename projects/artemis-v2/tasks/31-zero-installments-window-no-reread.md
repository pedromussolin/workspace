+++
card = "TS-6115"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
relates = ["TS-6098", "TS-6054"]

[tracker]
status = "todo"
priority = "Medium"
due = 2026-12-31
sprint = ""
synced = 2026-12-09
+++
# 31 — Zeradas: rodada agendada sem reler o dia anterior

## Contexto

A rodada agendada da baixa das parcelas zeradas lê da 00:00 do dia anterior ao início da última
execução com sucesso até agora (`cessao/api/liquidacao/parcelas_zeradas.py:364`, commit
`2103e3267`). Com uma rodada por dia útil, cada dia de envio de lote e de criação de processo entra
em duas rodadas. **[C]**

O dia a mais cobre o contrato cedido depois do dia do envio do lote ou da criação do processo: a
rodada só lê contrato com `data_cessao` antes da 00:00 do dia da rodada (`parcelas_zeradas.py:203`,
`:232` e `:399`), e o cedido no dia fica para a rodada seguinte. **[C]**

Medidas do produto 80 em produção, versão `prod-be154bb` (Datadog, log "Baixa de parcelas zeradas
publicada", `env:production`, `@produto_id:80`, campos `enviados_desde`, `enviados_ate` e
`segundos_de_leitura`): **[C]**

- rodada manual de 08/12, janela de 07/12 00:00 a 08/12 00:00: 560,2 s de leitura;
- rodada agendada de 09/12 às 03:00, janela de 07/12 00:00 a 09/12 03:00: 570,3 s de leitura.

O dia 07/12 sozinho custou 560 s e foi lido nas duas rodadas. O limite brando da task é 1.080 s:
dois dias como esse na mesma janela passam do limite, e a rodada falha.

## A fazer antes de implementar

- Medir na réplica, nos produtos 4, 15, 80, 81 e 581, quantos contratos têm `data_cessao` depois
  do dia da criação do processo ou do dia do envio do lote do pagamento, e com quantos dias de
  diferença.
- **[H]** O fim de semana pode escapar já na regra de hoje: um processo criado na sexta e cedido na
  segunda fica fora da rodada de segunda (cedido no dia) e fora da janela de terça, que começa no
  domingo. Confirmar com a medida acima.
- Escolher a regra com a medida. Uma opção **[H]**: a janela começa no dia da última rodada, e uma
  leitura à parte busca os contratos com `data_cessao` desde a rodada anterior, sem depender do dia
  de criação ou de envio (conferir o índice de `data_cessao`).

## Pronto quando

- A rodada agendada lê cada dia de envio e de criação uma vez só, sem perder o contrato cedido
  depois desses dias, com teste dessa borda e do fim de semana.
- Em produção, a rodada agendada seguinte ao deploy termina com `sucesso` em todos os produtos
  ligados.
