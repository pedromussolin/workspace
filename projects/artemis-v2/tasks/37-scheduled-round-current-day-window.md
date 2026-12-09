+++
card = "TS-6126"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 37 — D43 passo 4a: rodada por horário só com lotes do dia com pagamento

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P5.

## Contexto
A rodada do fechamento por horário procura avulsos de qualquer data em todas as chaves: levou 255 s e 233 s nas rodadas das 16h e das 17h de 25/11.

## Desenho combinado
- As chaves da rodada passam a ser os vigentes abertos com lote `pendente` e com pagamento.
- Os avulsos entram pela janela do dia corrente.
- Sem migration.

## Pronto quando
- A rodada fecha as chaves que têm pagamento, sem a varredura de avulsos antigos, em teste.
- A consulta da rodada roda em segundos na réplica, às 16h.
