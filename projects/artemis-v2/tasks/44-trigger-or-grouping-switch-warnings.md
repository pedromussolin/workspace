+++
card = "TS-6133"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel-api", "apl-credit-whitelabel"]
+++
# 44 — D43: troca de gatilho ou de agrupamento com avisos e fechar e trocar

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P12.

## Contexto
Trocar o gatilho ou o agrupamento de um produto com lotes abertos ou remessa em andamento mistura regras no mesmo lote.

## Desenho combinado
- Rota nova de leitura na cessão: por produto, lotes abertos com pagamento, remessas em andamento e uma amostra para o aviso do automático.
- A troca é recusada durante um fechamento em andamento no produto e com remessa em `processando`, de ou para automático.
- Com lote aberto com pagamento: "fechar e trocar".
- Avisos no front, com as contagens da rota.

## Pronto quando
- A troca com lote aberto fecha e troca; com remessa em processamento, é recusada; em teste.
- O front mostra os avisos e o "fechar e trocar".
