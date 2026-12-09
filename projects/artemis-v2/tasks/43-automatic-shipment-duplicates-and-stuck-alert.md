+++
card = "TS-6132"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 43 — D43: remessa automática com o duplicado fora do total e alerta de remessa presa

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P11.

## Contexto
Na remessa automática, o pagamento duplicado é recusado, mas continua no total esperado, e a remessa nunca completa. A remessa presa não avisa ninguém.

## Desenho combinado
- O duplicado sai do total esperado.
- Remessa presa: alerta; nada fecha sozinho.

## Pronto quando
- A remessa com um duplicado recusado completa e fecha, em teste.
- A remessa presa gera alerta, com monitor no Datadog.
