+++
card = "TS-6129"
type = "feature"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel"]
+++
# 40 — D43 passo 2: conferência dos avulsos de hora em hora e diária

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P8.

## Contexto
O avulso apto que sobra depois da nova tentativa precisa voltar ao lote do seu dia, com alerta, sem que o fechamento volte a varrer avulsos de qualquer data.

## Desenho combinado
- De hora em hora: o avulso apto com mais tempo que a janela da nova tentativa, chegado hoje ou ontem, vai pela nova tentativa ao lote do dia em que chegou, com alerta.
- Uma vez por dia, pelo agendador em tabela: conta por produto os avulsos aptos criados depois de 24/11 21:46 UTC e os leva ao lote do seu dia, com alerta; na remessa, só alerta.
- A conferência diária aparece na aba Liquidação da configuração do produto, com rótulo, como a retomada das remessas.

## Pronto quando
- As duas conferências rodam pelo agendador em tabela, com um evento por execução, em teste.
- Monitor no Datadog para os avulsos aptos achados.
