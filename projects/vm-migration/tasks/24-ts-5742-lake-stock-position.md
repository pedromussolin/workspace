+++
card = "TS-5742"
type = "improvement"
epic = "TS-5704"
assignee = "dev-a0893bc9a2"
reporter = "dev-ae95329f82"
blocks = ["TS-5743", "TS-5732"]
blocked_by = ["TS-5726"]
docs = ["05-lake-stock-position.md"]

[tracker]
status = "in_progress"
priority = "Medium"
due = 2026-11-23
sprint = "TETRIS - Sprint 16.6.41"
synced = 2026-11-25
+++
# 24 — Posição de ativos no data-lake-api: lista opcional e VLTS I

## Contexto

Lista de contratos opcional, com a resposta completa, sem paginação (T89), na rota de posição de ativos, e ramo credit_portfolio (VLTS I). O endpoint da prévia SQL saiu com o editor livre (T81), e o write-off tem rota própria (T83).

## Pronto quando

Ramos com testes e SQL em src/infra/redshift/queries.

