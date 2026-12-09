+++
card = "TS-6124"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 35 — D43: envio à administradora logo depois do commit e reenvio do lote parado

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P3.

## Contexto
O lote fechado espera outras etapas antes de ir à administradora, e um lote que fica `pendente` sem envio só volta por ação manual. O envio passa a sair logo depois do commit do fechamento, antes de qualquer conferência, e a rotina de retomada reenvia o lote parado.

## Desenho combinado
- Enviar logo depois do commit do fechamento.
- A rotina de 30 min reenvia o lote `pendente` com fechamento registrado há mais de 15 min e sem envio.
- A tentativa 2 que encontra "nada a fechar" reenvia os lotes que a tentativa 1 registrou para a mesma chave.

## Pronto quando
- O fechamento por chave e por remessa envia o lote logo depois do commit, em teste.
- O lote parado há mais de 15 min é reenviado uma vez pela rotina, com log.
- Monitor no Datadog para o reenvio do lote parado.
