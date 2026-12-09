+++
card = "TS-6140"
type = "feature"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao", "apl-credit-whitelabel-api", "apl-credit-whitelabel"]
+++
# 51 — TS-5733 card 8: recarga manual do cache da configuração

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P20.

## Contexto
Gravação direto no banco nas tabelas de configuração só vale quando o TTL do cache vence.

## Desenho combinado
- Cessão: `POST /produto/config/recarregar-cache`, que incrementa a versão do cache e loga quem pediu.
- BFF: escopo `product-settings-cache` com a ação `run`, na página de configuração do produto.
- Front: botão no cabeçalho da tela de configuração, visível com a permissão, com carregando e aviso de sucesso ou erro.
- Papel `product-settings-cache:run` criado e atribuído no Azure, em sandbox e produção, antes do deploy.

## Pronto quando
- O botão recarrega o cache, e a próxima requisição lê o valor novo, em teste.
- Sem a permissão, o botão não aparece e a rota recusa.
