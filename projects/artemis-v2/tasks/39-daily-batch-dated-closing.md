+++
card = "TS-6128"
type = "feature"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel-api", "apl-credit-whitelabel"]
+++
# 39 — Lote do dia: marcação com data fecha um lote por dia de chegada

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P7.

## Contexto
Com o lote do dia, a marcação de data da tela Fechar lotes (até 3 meses para trás) traz avulsos de vários dias. Cada dia vira um lote próprio, com a opção de juntar tudo no lote da linha.

## Desenho combinado
- Prévia na réplica, com a lista dos dias.
- Rota de escrita com a chave, a data e a escolha; valida o teto de 3 meses.
- Um job fecha um dia por vez, do mais antigo ao mais novo, com um fechamento comum por dia.
- Progresso na tela e "tentar de novo" só nos dias com falha.
- Duas rotas no BFF, com a permissão do fechamento.

## Pronto quando
- A marcação com 5 dias fecha 5 lotes, cada um com os avulsos do seu dia; com a falha forçada de um, os outros fecham, e o "tentar de novo" fecha só ele; em teste.
- "Tudo no lote da linha" gera um lote só, com o log dos dias.
- O clique na linha de um dia durante o job é recusado.
