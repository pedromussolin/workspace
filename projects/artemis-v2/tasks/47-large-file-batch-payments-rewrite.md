+++
card = "TS-6136"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 47 — TS-5733 card 4b: pagamentos do lote de arquivo grande com a consulta reescrita

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P16.

## Contexto
No produto 1901, uma remessa tem até 146 mil processos divididos entre lotes. Acima do orçamento da listagem de pagamentos de um lote (L3), os números do arquivo ficam indisponíveis.

## Desenho combinado
- Ler em ordem os pagamentos do lote e os processos da remessa, cruzar na memória e buscar um a um só os que não casam.
- Ler em ordem também os pagamentos dos outros lotes do produto na janela da remessa, pelo índice do lote.
- Forçar a busca pelo índice de `proc_id` por remessa.
- Começar medindo a leitura em ordem na réplica. Se não couber no orçamento, um botão por remessa no diálogo de CNAB.

## Pronto quando
- O maior lote do 1901 em 7 dias mostra os números do arquivo dentro do orçamento, medido na réplica, ou o botão por remessa está entregue.
