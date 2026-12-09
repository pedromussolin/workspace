+++
card = "TS-6123"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 34 — Soma dos lotes abertos pelo índice do lote, sem o cadastro (L2)

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P2.

## Contexto
A listagem de lotes fake (L2) soma cada lote aberto passando por parcela, contrato e processo do contrato, tabelas grandes que saem do disco; chegou a 360 s na cessão. Somar pelo índice do lote, sem o cadastro, custa ~6,6 µs por pagamento, contra ~680 µs hoje. Nenhum pagamento de contrato apagado entrou em lote desde 24/11, então o total não muda.

## Desenho combinado
- Manter a forma por lote (`LATERAL`) de hoje, tirando as junções com parcela, contrato e processo do contrato e a opção de incluir apagados; o fundo vem da chave do vigente.
- Não reescrever como junção simples: o planejador passa a varrer a tabela inteira.
- A lista de pagamentos da linha usa o mesmo critério, para o total bater com a lista.

## Pronto quando
- A L2 lista os lotes abertos de um dia como 26/11 em poucos segundos, na réplica.
- O total de cada lote aberto é igual ao da regra completa, em teste de integração.
