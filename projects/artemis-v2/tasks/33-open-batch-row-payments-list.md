+++
card = "TS-6122"
type = "bug"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 33 — B-R1: lista de pagamentos da linha do lote aberto em duas consultas indexadas

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P1.

## Problema
Na tela Fechar lotes, a lista de pagamentos da linha de um lote aberto não abre desde 25/11. A consulta junta, com um OR, os avulsos da chave na janela e os pagamentos do lote aberto (subconsulta do vigente). Com lotes abertos de dezenas de milhares de pagamentos, o Postgres não usa os índices, e a rota `/fake-batches/payments` continua rodando muito depois de o BFF desistir, em 120 s.

## Evidência
Datadog, 30 dias até 09/12: a rota `/fake-batches/payments` teve mediana de 15 min e chegou a 2,6 h, com 500 depois de 1 a 47 min. O BFF desiste em 120 s.

## Solução proposta
Trocar o OR por duas consultas indexadas unidas por `UNION ALL`: os pagamentos do lote aberto pelo índice do lote e os avulsos pelo índice parcial dos pagamentos sem lote. Teto de 25 s por consulta na rota, por `limitar_tempo_das_consultas`. A forma definitiva, por dia, vem com o lote do dia.

## Pronto quando
- A lista da linha abre em poucos segundos num lote aberto de dezenas de milhares de pagamentos, medida na réplica.
- A contagem e a página batem com a lista de antes, em teste de integração no Postgres.
- Nenhuma consulta da rota passa de 25 s.
