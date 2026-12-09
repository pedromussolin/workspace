+++
card = "TS-6139"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "platform-cessao-argocd"]
+++
# 50 — TS-5733 card 7: cache da configuração nas rotas mais chamadas da API

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P19.

## Contexto
Produto, fundo, regra e afins quase não mudam e são lidos do banco a cada requisição. O cache já existe nos workers e passa a valer na API.

## Desenho combinado
- Medir no DBM as consultas às 7 tabelas por rota e fechar a lista de rotas a migrar, aprovada antes do código.
- Decorator por rota que abre o cache, só nas rotas migradas; as rotas de escrita da configuração ficam fora.
- As leituras dessas rotas passam pelas funções do cache.
- TTL no Parameter Store; as duas linhas saem do argocd no mesmo deploy.

## Pronto quando
- As consultas às 7 tabelas caem nas rotas migradas, medidas no DBM antes e depois.
- A gravação pela tela invalida na hora, em teste.
