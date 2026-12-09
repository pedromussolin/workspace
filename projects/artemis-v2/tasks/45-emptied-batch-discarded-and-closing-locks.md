+++
card = "TS-6134"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 45 — D43: lote que fica vazio vira descartado e travas do fechamento

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P13.

## Contexto
O lote que fica sem pagamento por exclusão, apagamento ou troca de lote continua `pendente` e aparece na fila. A trava da linha no fechamento pode se perder sem aviso.

## Desenho combinado
- O lote que fica vazio sai na mesma transação, como `descartado`, com o vigente fechado; o apagamento de contrato não muda.
- Trava da linha perdida: depois de duas renovações falhas seguidas, o fechamento para.
- Medir e logar a espera do fechamento atrás da trava compartilhada das entradas.

## Pronto quando
- Exclusão, apagamento e troca que esvaziam o lote o deixam `descartado`, em teste.
- O fechamento para depois de duas renovações falhas da trava, em teste.
- Log da espera pela trava do vigente.
