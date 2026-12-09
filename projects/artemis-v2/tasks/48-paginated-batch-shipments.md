+++
card = "TS-6137"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel-api", "apl-credit-whitelabel"]
+++
# 48 — TS-5733 card 5: remessas do lote paginadas e números do arquivo indisponíveis

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P17.

## Contexto
A listagem de lotes reais (L1) devolve todas as remessas de cada lote: centenas de milhares no produto 80, até 23 MB por lote.

## Desenho combinado
- A L1 devolve a quantidade de remessas e até 20 delas; o diálogo de CNAB lê por uma rota paginada, que pagina pelo índice do lote e busca o processo só dos da página.
- Na L3, o parâmetro do front novo liga o escopo "indisponível"; sem ele, a cessão devolve números, nunca nulo.
- BFF com o campo do escopo e os números opcionais; rótulos no front.

## Pronto quando
- O diálogo de CNAB pagina as remessas de um lote do 80.
- O BFF de hoje continua funcionando com a cessão nova.
- Sobe no mesmo deploy dos totais nas listagens (TS-5733).
