+++
card = "TS-6130"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel-api", "apl-credit-whitelabel"]
+++
# 41 — D43 passo 4b: fechamento com os avulsos do dia e marcação de até 3 meses

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P9.

## Contexto
Todo fechamento leva os pagamentos sem lote da chave, de qualquer data; na sandbox, um fechamento levou avulsos de 2021 e 2022. Cada lote passa a levar só os avulsos aptos do seu dia; na tela, uma marcação permite escolher uma data de até 3 meses para trás.

## Desenho combinado
- Horário e automático: os avulsos aptos do dia de cada lote.
- Tela sem a marcação: o mesmo dia; com a marcação, um campo de data de no máximo 3 meses para trás.
- Um predicado só para a contagem do diálogo, o pré-teste do pedido e o fechamento; a contagem é feita na hora, só da chave clicada.
- Conferir antes de procurar: contar os avulsos aptos sob a trava do vigente; alerta só para o que não devia ser avulso.
- Índice dos avulsos por migration, com `CREATE INDEX CONCURRENTLY IF NOT EXISTS` e a mesma definição de produção.

## Pronto quando
- Os fechamentos por horário, automático e pela tela levam só os avulsos da janela, em teste de integração.
- A tela recusa data com mais de 3 meses.
- O EXPLAIN das contagens na réplica, às 16h, roda em poucos segundos.
