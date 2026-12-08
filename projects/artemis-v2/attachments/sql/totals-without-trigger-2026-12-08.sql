-- Medições de 08/12/2026 na réplica para o desenho da TS-5733 sem gatilho (decisão 23a).
-- Rodar uma por vez, em sessão só leitura, com statement_timeout. Resultados em
-- ../../evidence/totals-without-trigger-replica-2026-12-08.md.

-- 1. Soma de todos os vigentes abertos pelo índice do lote, sem a cadeia do cadastro, lote a lote.
explain (analyze, buffers)
select v.liquidacao_lote_id, t.pagamentos, t.valor
from liquidacao_lote_vigente v
cross join lateral (
    select count(*) as pagamentos, sum(lp.valor_pago) as valor
    from liquidacao_pagamento lp
    where lp.liquidacao_lote_id = v.liquidacao_lote_id
) t
where v.fechado = false;

-- 2. A mesma soma como join simples (só o plano: executada, passou de 60 s).
explain
select lp.liquidacao_lote_id, count(*) as pagamentos, sum(lp.valor_pago) as valor
from liquidacao_lote_vigente v
join liquidacao_pagamento lp on lp.liquidacao_lote_id = v.liquidacao_lote_id
where v.fechado = false
group by 1;

-- 3. Os lotes abertos como a listagem de lotes fake os lista (vigente aberto e lote `pendente`).
explain (analyze, buffers)
select v.liquidacao_lote_id, t.pagamentos, t.valor
from liquidacao_lote_vigente v
join liquidacao_lote_processo l on l.id = v.liquidacao_lote_id
cross join lateral (
    select count(*) as pagamentos, sum(lp.valor_pago) as valor
    from liquidacao_pagamento lp
    where lp.liquidacao_lote_id = v.liquidacao_lote_id
) t
where v.fechado = false
  and l.estado_atual = 'pendente';

-- 4. Pagamentos de contrato apagado desde 24/11 nos lotes dos vigentes abertos, a partir dos
--    apagados (índice parcial de data_delete). Sem o filtro de data, o plano varre contrato_parcela.
explain (analyze, buffers)
select lp.liquidacao_lote_id, count(*) as pagamentos, sum(lp.valor_pago) as valor
from contrato_processo cp
join contrato c on c.processo_uuid = cp.uuid
join contrato_parcela pa on pa.contrato_id = c.id
join liquidacao_pagamento lp on lp.parcela_id = pa.id
join liquidacao_lote_vigente v on v.liquidacao_lote_id = lp.liquidacao_lote_id and not v.fechado
where cp.data_delete >= '2026-11-24'
group by 1;

-- 5. Envios (proc_id) por produto nos últimos 7 dias e quantos tinham um pagamento só.
select produto_id,
       count(*) as envios,
       count(*) filter (where processos = 1) as envios_de_um,
       sum(processos) as processos
from (
    select produto_id, proc_id, count(*) as processos
    from liquidacao_processo
    where data_criacao >= now() - interval '7 days'
    group by produto_id, proc_id
) r
group by produto_id
order by envios desc;

-- 6. A mesma pergunta para um produto só, numa amostra de até 1.000 processos (trocar PRODUTO).
explain (analyze, buffers)
select count(*) as processos, count(distinct proc_id) as envios
from (
    select proc_id
    from liquidacao_processo
    where produto_id = PRODUTO
      and data_criacao >= now() - interval '7 days'
    limit 1000
) u;
