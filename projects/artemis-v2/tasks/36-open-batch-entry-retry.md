+++
card = "TS-6125"
type = "improvement"
epic = "TS-5278"
assignee = "dev-ae95329f82"
reporter = "dev-ae95329f82"
repos = ["platform-cessao"]
+++
# 36 — D43: nova tentativa do pagamento que não entrou no lote aberto

Plano: [32-sprint-performance-plan](32-sprint-performance-plan.md), P4.

## Contexto
Numa rajada de chegadas da mesma chave, a entrada no lote aberto desiste depois de 2 s esperando a trava do vigente, e o pagamento fica avulso: 119 recuos em 24 h, de 0,08% a 0,22% das entradas dos produtos 80, 4 e 713. Pagamento avulso não deve existir.

## Desenho combinado
- O recuo agenda uma nova tentativa numa tarefa própria, publicada depois do commit do `cadastrado`, na fila `liquidacao_lote_celery`; a publicação nunca levanta erro.
- Espera crescente a partir de 30 s, até ~10 min do recuo, com sorteio nos intervalos.
- A tarefa entra no lote aberto numa transação curta, refazendo a entrada da liquidação inteira pela mesma função.
- Termina sem erro quando o pagamento já tem lote ou a liquidação saiu de `cadastrado`; ao esgotar, um ERROR por liquidação.
- O pagamento barrado pela regra D9 na entrada vira aviso.
- O interruptor e o portão valem na hora da tentativa.

## Pronto quando
- O pagamento que recua entra no lote aberto pela nova tentativa, em teste de integração com a trava ocupada.
- Eventos próprios no log e monitores de "esgotou" e de "falha ao publicar" no Datadog.
