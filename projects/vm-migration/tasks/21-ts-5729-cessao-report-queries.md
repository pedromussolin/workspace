+++
card = "TS-5729"
type = "feature"
epic = "TS-5704"
assignee = "dev-a0893bc9a2"
reporter = "dev-ae95329f82"
blocks = ["TS-5730", "TS-5731"]
blocked_by = ["TS-5726"]
docs = ["04-cessao-report-queries.md"]

[tracker]
status = "in_progress"
priority = "Medium"
due = 2026-11-23
sprint = "TETRIS - Sprint 16.6.41"
synced = 2026-11-25
+++
# 21 — Rota de consulta de contratos no platform-cessao

## Contexto

Consulta Contratos, sem paginação, lendo a réplica como os scripts (T89). Saíram com o editor livre (T81): namespace novo, cursor, prévia SQL, rota de opções dos filtros e token de serviço.

A consulta Contratos também filtra pela data de vencimento da parcela, para a cobrança diária do FIDC Fornecedores (títulos que vencem no dia).

## Pronto quando

- Rota com testes e documentação.
- Filtro por vencimento da parcela coberto por teste.
