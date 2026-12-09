+++
card = "TS-6138"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 49 — TS-5733 card 6: totais guardados na listagem de lotes de cessão

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P18.

## Contexto
A listagem de lotes de cessão (L4) levou de 24 s a mais de 120 s na réplica.

## Desenho combinado
- Começa pelo levantamento dos caminhos que mudam contrato sem passar pelo ORM, que um listener em `Contrato` não veria, com a decisão de seguir.
- Depois: tabela de totais, invalidação em `Contrato`, carga e leitura na L4, com os mesmos números de hoje.

## Pronto quando
- Levantamento entregue e decidido.
- A L4 lê os totais com os mesmos números de hoje, em teste.
