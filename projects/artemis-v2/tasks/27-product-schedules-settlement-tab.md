+++
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["apl-credit-whitelabel-api", "apl-credit-whitelabel"]
relates = ["TS-5749", "TS-5748"]
+++
# 27 — Agendamentos por produto na aba Liquidação

## Contexto

Achado da release de 01/12, para a próxima sprint. Decisão de 01/12 (`decisions.md`): os
agendamentos por produto da liquidação, a baixa das parcelas zeradas (TS-5749) e a dos
cancelamentos incompletos (TS-5748), entram na aba Liquidação da tela de configuração do produto,
para ligar, desligar e rodar um dia que faltou. Hoje eles só se ligam pela API da cessão.

- **BFF [C]:** a lista dos agendamentos da liquidação esconde, e a alteração recusa como "não
  encontrado", todo agendamento com `produto_id` no payload: `src/modules/product_settings/business.py:125`
  (`_is_product_schedule`), `:222` (lista) e `:234` (alteração), no commit `2bc0f37`.
- **Cessão [C]:** já tem o que a tela precisa, sem mudança. `POST /agendamento/<chave>/executar`
  dispara na hora, mesmo com o agendamento desligado, e o `payload` do corpo sobrepõe o do
  agendamento (`cessao/api/agendamento/viewer.py:245`, `cessao/agendamento/service.py:368`);
  `GET /agendamento/<chave>/execucoes` lista as execuções. Só os cancelamentos incompletos aceitam
  o `dia` (AAAA-MM-DD, `cessao/tasks/cancelamentos_incompletos.py:14`); as zeradas recebem só o
  produto e olham as parcelas abertas na hora (`cessao/tasks/parcelas_zeradas.py:12`). Commit
  `89afecbd3`.
- **Front [C]:** a aba já mostra os agendamentos gerais da liquidação, em
  `src/app/features/product-settings/liquidation-settings/liquidation-schedules/` (commit
  `fc3ad6d0`).

## Pronto quando

- Na aba Liquidação de um produto aparecem os agendamentos dele (zeradas e cancelamentos
  incompletos), com o estado, o horário e as últimas execuções.
- Dá para ligar e desligar cada um, e rodar na hora; nos cancelamentos incompletos, informando o
  dia que faltou.
- A lista dos agendamentos gerais continua sem os agendamentos por produto.
- Conferido na sandbox com o produto 15.
