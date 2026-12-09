+++
card = "TS-6135"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "platform-cessao-argocd"]
+++
# 46 — TS-5733 card 3: base dos totais guardados dos lotes de liquidação

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P14.

## Contexto
As listagens de lotes somam os pagamentos linha a linha, passando pelo cadastro: 21,6 s nos lotes reais e de 6,8 s a mais de 120 s nas outras, na réplica. O total de cada lote fechado passa a ser calculado uma vez, logo depois do fechamento, e gravado; nada roda no banco a cada gravação de pagamento.

## Desenho combinado
- Schema `totals` com o GRANT ao usuário da aplicação na mesma migration, tabela de interruptores e tabela de totais dos lotes de liquidação: uma linha por lote fechado, sem chave estrangeira para as tabelas principais.
- Alembic olhando o schema novo.
- Decorator e listener que marcam o total como velho na mesma transação, sem derrubar a gravação se o schema faltar ou sem permissão.
- A marca em todo fechamento de vigente; o reenvio de lote fecha o vigente antes de voltar a `pendente`.
- Tarefa de cálculo em blocos, com a soma na réplica e a cerca de LSN, numa fila própria.
- Conferência noturna com teto e monitor.
- Comando do interruptor e do recálculo.

## Pronto quando
- O fechamento grava o total do lote pela tarefa, em teste de integração.
- A gravação principal funciona com o schema ausente e sem GRANT.
- A conferência acusa e corrige um lote sem a marca.
- Revisão da DBA antes de produção.
