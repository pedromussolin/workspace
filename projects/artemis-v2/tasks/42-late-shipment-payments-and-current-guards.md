+++
card = "TS-6131"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 42 — D43 passo 4c: retardatário de remessa e guardas do vigente

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P10.

## Contexto
Pagamento de remessa nunca vai para outro lote. Faltam as guardas dos casos de borda da remessa e do vigente.

## Desenho combinado
- Retardatário (pagamento que vira `cadastrado` depois de a remessa fechar): na remessa por remessa, só alerta, sem lote novo.
- Remessa em `fechando` conta como `fechada` para o pagamento que vira `cadastrado` nesse intervalo.
- Guarda do par (remessa, fundo, originador) no vigente.
- O gancho do fim da remessa automática pede também as chaves dos lotes abertos com pagamento da remessa.
- A linha `origem:` não leva pagamento de remessa.

## Pronto quando
- Cada guarda tem teste de integração.
- Monitor no Datadog para o retardatário.
