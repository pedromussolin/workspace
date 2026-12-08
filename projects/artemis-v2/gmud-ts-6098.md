# GMUD — hotfix TS-6098 (baixa das parcelas zeradas do produto 80)

> **Status (08/12/2026, 20:20):** validada na sandbox; publicada no portal como GDM-388.

PRs: #2852 (hotfix/TS-6098-zeradas-80-leitura-menor → `master`, commit `2103e3267`) e #2853
(cópia da sandbox, mergeada em 08/12 às 18:57, `ebf6d5dea`).

Tipo: Mudança não programada

## Início / Fim

08/12/2026, das 20:20 às 20:40 (horário de Brasília).

## Summary

Liquidação: baixa das parcelas zeradas do produto 80 volta a funcionar

## Descrição

**Contexto**
- Desde 08/12, a baixa das parcelas zeradas do produto 80 (fechamento com baixa de R$ 0 da parcela
  aberta que não tem mais nada a receber, às 03:00 dos dias úteis) não termina: a rodada das 03:00
  de 08/12 foi cancelada pelo limite de 120 s de uma consulta (275 s de execução), e a rodada
  manual de 07/12, às 11:44, foi interrompida pelo limite de 540 s da tarefa (581 s). Fonte:
  `agendamento_execucao`, réplica de produção. As parcelas zeradas do 80 estão sem baixa desde a
  última rodada com sucesso, em 07/12 às 03:00, e cada rodada que falha faz a seguinte cobrir mais
  dias.
- O tempo vai em ler, não em baixar: na rodada de 07/12, 400,6 s de 412 s foram leitura (trace do
  Datadog). Os lotes do 80 enviados em 07/12 têm 824.860 pagamentos, 97% deles de baixa, que já
  fecha a parcela; e o 80 cadastrou 459 mil processos em 07/12, lidos numa instrução só.

**O que muda**
- **platform-cessao** (PR #2852 para a `master`):
  - a conferência das parcelas pagas lê só as que tiveram pagamento parcial ou estorno no lote: nos
    lotes de 07/12, de 824.860 para 23.710 parcelas;
  - a consulta das parcelas de valor nominal zero roda em fatias de 10 minutos, cada uma bem abaixo
    do limite de 120 s;
  - o limite da tarefa passa de 540 s para 1.080 s; o limite duro passa a ser o brando mais o
    statement timeout da consulta mais 60 s (1.260 s com os valores padrão);
  - quatro parâmetros passam a vir de variáveis de ambiente, lidas pelo `CessaoConfig` quando o
    pod sobe: `BAIXA_PARCELAS_ZERADAS_TEMPO_LIMITE_S` (1080), `..._TIMEOUT_CONSULTA_MS` (120000),
    `..._TAMANHO_DO_BLOCO` (5000) e `..._FATIA_MINUTOS` (10); valor ausente, inválido, zero ou
    negativo cai no padrão;
  - o resultado de cada rodada registra quantas parcelas foram conferidas e o tempo de leitura.
- **Parameter Store:** as quatro variáveis já criadas em 08/12 com os valores padrão, no caminho
  da cessão em produção e na sandbox (caminhos no arquivo privado do projeto); a versão em
  produção hoje não as lê.
- **platform-cessao-argocd:** tag nova em `asgard-production` (hoje `prod-5f1dcf6`, a release de
  08/12, #2851). O `viva-production` (hoje `prod-0dea914`) não muda nesta GMUD.

**O que não muda**
- O critério das zeradas, o horário (03:00 dos dias úteis), a janela de cada rodada e os
  agendamentos ligados (4, 15, 80, 81 e 581).
- Sem migration nem dependência nova.

**Há mudança no banco:** não.

## Prioridade

High

## Link Tarefa

- TS-6098 (link no Jira da empresa)

## Há mudança no banco?

Não

## Risco

**Baixo.**
- **O filtro deixa de ver uma parcela que um pagamento de baixa deixou aberta com saldo zero** → ela
  não é baixada por esta rotina → segura: todo pagamento que não é parcial nem estorno fecha a
  parcela e zera o saldo (`cessao/dataclass.py:246-280` e `cessao/database/models.py:3931-3941`);
  num lote real de 04/12, as 34.196 parcelas pagas com baixa estavam todas fechadas.
- **Volume maior que o medido numa fatia de 10 minutos** → uma consulta pode passar de 120 s e a
  rodada falha como hoje → segura: a pior fatia medida tem ~70 mil processos do 80 (07/12, das 08:00
  às 08:10), com projeção de 15 a 30 s; se acontecer, a fatia e o timeout mudam no Parameter Store,
  com reinício do worker, sem deploy; o resultado de cada rodada mostra o tempo de leitura.
- **Rodada mais longa ocupa um processo do worker por mais tempo** (limite de 18 min, antes 9) →
  menos capacidade na fila `liquidacao_lote_celery` nesse intervalo → segura: roda às 03:00, fora do
  horário dos lotes; projeção de 2,5 a 7 min para a rodada de 09/12; o `worker` tem 15 réplicas.
- **Deploy no meio de uma rodada** → o pod que sai é encerrado; a mensagem volta à fila
  (`acks_late`) e outro pod refaz a rodada; baixa repetida tem o mesmo hash e a parcela fechada
  recusa a baixa → segura: deploy fora das 03:00 e rodadas manuais só depois do deploy.

## Impacto

- **Operação:** as parcelas zeradas do produto 80 voltam a ser fechadas às 03:00, e o atraso desde
  07/12 é baixado na primeira rodada depois do deploy.
- **Banco da cessão:** sem mudança de esquema; as baixas entram como pagamentos de liquidação do
  produto 80 (baixa de R$ 0, extrato `parcelas_nulas`).
- **Infra:** leitura na réplica em instruções menores (até ~450 por rodada de 3 dias, as vazias em
  milissegundos); worker `worker`, fila `liquidacao_lote_celery`.
- **Deploy:** reinício dos pods da cessão no asgard, sem indisponibilidade prevista; sem migration;
  as variáveis novas já estão no Parameter Store.

## Plano de implantação

**Antes da janela**
- Merge da PR #2852 na `master`; a tag a subir contém o commit `2103e3267`
  (`git merge-base --is-ancestor`), e entre `prod-5f1dcf6` e ela só entram os commits da #2852.

**Na janela**
1. Trocar a tag pela `prod-<sha>` do merge da #2852 em `asgard-production` no
   `platform-cessao-argocd` e sincronizar.
2. Conferir: pods novos em Running, sem reinício; a versão nova (`prod-<sha>`) no Datadog, sem
   erro novo.
3. Recuperar o atraso, conforme o horário do deploy:
   - até ~22:00: rodada manual de 07/12, `POST /agendamento/<chave do 80>/executar` com
     `{"solicitado_por": "...", "payload": {"enviados_desde": "2026-12-07", "enviados_ate":
     "2026-12-07"}}`; conferir `sucesso`, o `total`, `parcelas_pagas_conferidas` e
     `segundos_de_leitura` no resultado da execução;
   - até 02:30 de 09/12: a rodada agendada das 03:00 cobre a janela sozinha;
   - se o deploy ficar para depois das 02:30: desativar o agendamento do 80 antes das 03:00
     (`PATCH /agendamento/<chave>` com `{"ativo": false}`); depois do deploy, duas rodadas manuais
     em sequência (07/12; depois, de 08/12 até agora, sem `enviados_ate`) e reativar o agendamento.

**Depois**
4. 09/12, 03:00: rodada agendada do 80 com `sucesso`, com a duração e os campos novos no resultado.
5. Rodadas das 03:00 do 4, do 15, do 81 e do 581 com `sucesso`.

## Plano de Rollback

1. Voltar a tag anterior (`prod-5f1dcf6`) em `asgard-production` e sincronizar.
2. Com a versão anterior, a rodada do 80 volta a falhar: desativar o agendamento do 80 até a nova
   correção.
3. Sem dado a desfazer no banco; uma baixa indevida sai com `DELETE /liquidacao/pagamentos` pelo
   `proc_id`, enquanto o lote não vai para a administradora.
4. As quatro variáveis podem ficar no Parameter Store: a versão anterior não as lê.

## Evidências de validação

- **Testes, branch do hotfix (`2103e3267`):** suíte inteira, 6.866 passam e 243 pulados; 25 testes
  de integração das zeradas com Postgres real. Novos: filtro do tipo de pagamento, fatias contíguas
  e as bordas entre elas, janela vazia, leitura das quatro variáveis, padrão para valor inválido ou
  não positivo, limite duro pelo timeout da consulta.
- **Testes, cópia da sandbox (`8054200e8`):** 7.567 passam, 244 pulados e 2 falhas fora do escopo,
  os testes da TS-6097 em `test/geradores/test_cessao_certifiqi.py` (versão da `westworld` na
  `sandbox`); o mesmo no CI do merge (execução `48170979611`: Build & Push com sucesso).
- **Sandbox, versão `sand-ebf6d5d`** (merge `ebf6d5dea`, contém `2103e3267`): tag trocada às 19:58
  (argocd `1513063`); todos os pods da cessão na versão nova, sem erro de aplicação (Datadog).
- **Sandbox, rodada manual do 80** (08/12, 23:13:51 a 23:13:57 UTC; execução `338e57f8`, task
  `ee0004fb`, trace `18182148021068417624`): janela de 01/12 00:00 a 08/12 20:13 (Brasília),
  ~1.130 fatias de 10 min; terminou com sucesso em 5,9 s, `segundos_de_leitura` 5,6, `total` 0 e
  `parcelas_pagas_conferidas` 0. A sandbox não tem lotes do 80 nessa janela: a rodada prova a
  versão, a leitura das variáveis e os campos novos; a seleção com dados está coberta pelos testes
  de integração e pelas medições na réplica.
- **Réplica de produção (08/12):** nos lotes do 80 enviados em 07/12, 800.617 pagamentos de baixa e
  24.243 parciais; `EXPLAIN` das consultas novas: a fatia de 10 min no pico usa o índice de
  `data_criacao`, e o filtro do tipo de pagamento não acrescenta leitura.
- **Datadog, trace da rodada de 07/12 em produção** (`271015337019950079`): 400,6 s de leitura em
  412 s; 382,8 s na conferência em blocos das parcelas pagas.
