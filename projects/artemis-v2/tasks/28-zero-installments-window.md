+++
type = "bug"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
relates = ["TS-5749"]
+++
# 28 — Zeradas: buscar só o que mudou desde a rodada anterior

## Contexto

Para a próxima sprint. O job das parcelas zeradas (`liquidacao.baixar_parcelas_zeradas`, TS-5749)
falha todo dia útil nos produtos 15 e 581. A consulta (`cessao/api/liquidacao/parcelas_zeradas.py:44`)
lê todas as parcelas das cessões do produto (850.673 cessões no 15 e 78.298 no 581) e passa do limite
de 2 min (`parcelas_zeradas.py:37`). Nenhum índice resolve. A falha não grava nada
(`parcelas_zeradas.py:119-129`). Até esta correção, os agendamentos do 15 e do 581 ficam desligados.

A correção é olhar só o que mudou desde a rodada anterior:
- ramo pago: as parcelas com pagamento nos lotes do produto enviados na janela
  (`data_envio_liquidacao`);
- ramo nominal zero: os processos do produto criados na janela.

Os dois ramos usam índices que já existem, e o segundo passo roda em blocos de ~5.000 parcelas, cada
instrução bem abaixo dos 120 s. Medido na réplica, a frio: 37,7 s no 15 (lote de 02/12) e 11,4 s no
581 (lotes de 01 e 02/12).

## A fazer antes de implementar

Decisões de regra do Pietro:
- **Janela:** começar do dia anterior ao da última execução com sucesso do agendamento, com teto de
  7 dias. Acima do teto, o job recusa e pede a rodada do acumulado. O dia de sobreposição cobre o
  contrato cedido no mesmo dia do envio do lote.
- **Acumulado:** rodar o critério atual uma vez, fatiado por faixas de processos do produto (cada
  fatia abaixo de 120 s, fora do horário), desde a saída de cada produto da VM (24/11 no 15, 30/11
  no 581).
- **Rede de segurança:** a janela não vê a parcela cujo saldo zera depois do envio do lote nem a que
  tem o nominal alterado depois do cadastro. Comparar o resultado do acumulado com o de uma janela
  mostra se esses casos existem; se existirem, uma rodada completa fatiada por semana os cobre.

## Pronto quando

- O job das zeradas busca pela janela, com teste da janela, do teto e da recusa acima do teto.
- Em produção, as zeradas do 15 e do 581 terminam com `sucesso` no horário (03:00 dos dias úteis), e
  a rodada única do acumulado foi feita.

## Como reproduzir

Ligar o agendamento das zeradas do produto 15 ou do 581 em produção e esperar a rodada: a execução
termina em `falha`, com o erro de `statement_timeout`, dois minutos depois do início.

## Evidência

- `agendamento_execucao` na réplica: as rodadas de 02/12 às 15:30 e de 03/12 às 03:00 do 15 e do 581
  terminaram em `falha` com `canceling statement due to statement timeout`, dois minutos depois do
  início.
- No Datadog, a consulta original passa de 120 s em produção; na réplica, só percorrer o 581 passa
  de 60 s.
