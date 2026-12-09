+++
card = "TS-6054"
type = "hotfix"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
relates = ["TS-5749"]

[tracker]
status = "done"
priority = "High"
due = 2026-12-03
sprint = ""
synced = 2026-12-09
+++
# 28 — Zeradas: buscar só o que mudou desde a rodada anterior

## Contexto

O job das parcelas zeradas (`liquidacao.baixar_parcelas_zeradas`, TS-5749) falha todo dia útil nos
produtos 15 e 581. A consulta (`cessao/api/liquidacao/parcelas_zeradas.py:44`) lê todas as parcelas
das cessões do produto (850.673 cessões no 15 e 78.298 no 581) e passa do limite de 2 min
(`parcelas_zeradas.py:37`). Nenhum índice resolve. A falha não grava nada
(`parcelas_zeradas.py:119-129`).

A correção é olhar só o que mudou desde a rodada anterior:
- ramo pago: as parcelas com pagamento nos lotes do produto enviados na janela
  (`data_envio_liquidacao`);
- ramo nominal zero: os processos do produto criados na janela.

Os dois ramos usam índices que já existem. Medido na réplica, a frio: 37,7 s no 15 (lote de 02/12) e
11,4 s no 581 (lotes de 01 e 02/12).

## Por que não espera a release

As parcelas zeradas do 15 e do 581 estão sem baixa desde a saída de cada produto da VM (24/11 no 15,
30/11 no 581), e o job falha em todo dia útil até a correção.

## Desenho combinado

- **Rodada agendada:** a janela começa no dia anterior ao início da última execução com sucesso do
  agendamento do produto (`liquidacao.baixa_parcelas_zeradas_produto_<id>`), com teto de 7 dias.
  Sem execução com sucesso, ou acima do teto, o job recusa e pede a rodada manual.
- **Rodada manual:** parâmetros opcionais `enviados_desde` e `enviados_ate` (AAAA-MM-DD, Brasília),
  pela execução manual da API, sem teto e sem ler o histórico.
- **Leitura:** o primeiro passo busca as parcelas pagas lote a lote; o segundo confere o critério de
  30/11 em blocos de ~5.000 parcelas; cada instrução com o limite de 2 min.
- **Acumulado:** execuções manuais desde 24/11 no 15 e desde 30/11 no 581, fatiadas para caber no
  limite da task (540 s), em ordem de data, a última até hoje.
- **Rede de segurança:** a janela não vê a parcela cujo saldo zera depois do envio do lote nem a que
  tem o nominal alterado depois do cadastro. Depois do deploy, comparar uma vez a varredura completa
  com a janela na réplica; rodada completa semanal só se aparecerem casos.

## Pronto quando

- O job das zeradas busca pela janela, com teste da janela, do teto, da recusa e dos parâmetros da
  rodada manual.
- Em produção, a rodada do acumulado foi feita no 15 e no 581, e a rodada agendada seguinte termina
  com `sucesso`.

## Como reproduzir

Com o agendamento das zeradas do produto 15 ou do 581 ligado em produção, esperar a rodada: a
execução termina em `falha`, com o erro de `statement_timeout`, dois minutos depois do início.

## Evidência

- `agendamento_execucao` na réplica: as rodadas de 02/12 às 15:30 e de 03/12 às 03:00 do 15 e do 581
  terminaram em `falha` com `canceling statement due to statement timeout`, dois minutos depois do
  início.
- No Datadog, a consulta original passa de 120 s em produção; na réplica, só percorrer o 581 passa
  de 60 s.
