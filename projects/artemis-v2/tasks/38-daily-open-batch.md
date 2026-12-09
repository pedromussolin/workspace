+++
card = "TS-6127"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel"]
+++
# 38 — Lote do dia: o pagamento entra no lote aberto do dia de chegada

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P6.

## Contexto
O lote aberto recebe pagamentos de vários dias, e o fechamento procura avulsos de 7 dias. Com o lote do dia, cada pagamento entra no lote aberto da chave do dia em que chegou, no horário de Brasília; cada dia tem o seu fechamento, e cada lote leva os avulsos do seu dia. Vale para todos os gatilhos, menos por remessa e o arquivo de renegociação.

## Desenho combinado
- Coluna `dia` em `liquidacao_lote_vigente`, com dois índices únicos parciais no lugar da restrição atual; migration com `lock_timeout`. As linhas de hoje ficam com `dia` nulo e fecham como hoje.
- Interruptor no Parameter Store, desligado no deploy e ligado depois de todos os pods na versão nova.
- Fechamento por dia, na rodada e no gancho do automático.
- Listagem por dia de Brasília e a lista da linha em duas consultas indexadas; a chave da linha ganha a data no fim.
- Front: o dia na linha e o aviso de outros dias abertos da chave.

## Pronto quando
- Passam os testes de integração da virada (23:59 e 00:01), da corrida da primeira entrada do dia, do dia já fechado, da chave com 3 dias abertos, do interruptor e da renegociação.
- A migration sobe e desce numa cópia com as linhas de hoje.
- Na sandbox, com o interruptor ligado, cada dia fecha no seu lote.
